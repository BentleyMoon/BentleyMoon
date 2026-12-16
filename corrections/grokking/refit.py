"""Independent reconstruction of the recorded GROK-S V2 distribution comparison. No training."""
from pathlib import Path
import itertools, os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.optimize import minimize
from scipy.special import log_ndtr
import csv
with Path(__file__).with_name("runs.csv").open(encoding="utf-8-sig", newline="") as source:
    rows=[{k: (float(v) if v else None) for k,v in r.items() if k!="source_sha256"} for r in csv.DictReader(source)]
for r in rows:
    assert r["delay"] is None or r["delay"] == r["grok_step"] - r["saturate_step"]
grid=set(itertools.product([0,.5,.8,.95],[.1,.15,.2,.25,.3,.35,.45,.6,1.],range(5)))
assert len(rows)==180 and {(r['sparsity_target'],r['wd'],r['seed']) for r in rows}==grid and all(r['p']==97 for r in rows)
s=np.array([r['sparsity_target'] for r in rows])
w=np.log([r['wd'] for r in rows])
ok=np.array([r['delay'] is not None for r in rows])
y=np.log([max(1,r['delay'] if r['delay'] is not None else (r.get('max_steps_used') or r['step_count'])-(r.get('saturate_step') or 0)) for r in rows])
# One intercept and one slope per sparsity. All groups share the scale parameter.
X=np.array([v for k in (0,.5,.8,.95) for v in (s==k,w*(s==k))],float).T
print('Events by sparsity:',[(k,int(sum(ok & (s==k))),int(sum(s==k))) for k in (0,.5,.8,.95)])
print('No recorded saturation:',sum(r['saturate_step'] is None for r in rows))
def loss(t,dist):
    sig=np.exp(t[-1]); z=(y-X@t[:-1])/sig
    if dist=='lognormal':
        density=-.5*(np.log(2*np.pi)+z*z)
        survival=log_ndtr(-z)
    elif dist=='weibull':
        survival=-np.exp(np.minimum(100,z))
        density=z+survival
    else:
        survival=-np.logaddexp(0,z)
        density=z+2*survival
    return -np.where(ok,density-y-t[-1],survival).sum()
for family in ['lognormal','loglogistic','weibull']:
    results=[]
    for initial in [0.4,0.9]:
        fit=minimize(loss,[7.5,-1,7.5,-1,7.5,-1,17,0,np.log(initial)],args=(family,),method='L-BFGS-B',bounds=[(-30,30)]*8+[(-2.5,5)],options={'ftol':1e-13,'maxiter':1000,'maxls':60})
        if fit.success:results.append(fit)
    best=min(results,key=lambda fit:fit.fun)
    t=best.x
    expected={"lognormal":(1035.49,0.382,0.420),"weibull":(1013.40,0.704,0.814),"loglogistic":(1025.66,0.456,0.508)}[family]
    roots=[np.exp((t[0]-t[j])/(t[j+1]-t[1])) for j in (2,4)]
    if abs(best.fun-expected[0])>0.02 or max(abs(x-y0) for x,y0 in zip(roots,expected[1:]))>0.001:
        raise ValueError(f"Fit differs from recorded analysis for {family}")
    print(family,'NLL %.4f'%best.fun,'crossing at 50%, 80%:',*[round(float(np.exp((t[0]-t[j])/(t[j+1]-t[1]))),5) for j in (2,4)])
# No fitted crossing is reported at 95% sparsity. All runs there are censored.
