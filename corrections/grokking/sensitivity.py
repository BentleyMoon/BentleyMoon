"""Recheck crossings when the start of a delay is missing. Run beside runs.csv."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from collections import Counter
from pathlib import Path
from itertools import product
import csv
import hashlib
import numpy as np
from scipy.optimize import minimize, check_grad
from scipy.special import expit, log_ndtr

path = Path(__file__).with_name("runs.csv")
if hashlib.sha256(path.read_bytes()).hexdigest() != "8a7668681a703a3cbe183ba3e7e9428edb64ace04d77fa6f07d2dfd504936fbf":
    raise ValueError("Expected the 180-run correction table")
with path.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
groups = (0, .5, .8, .95)
s = np.array([float(r["sparsity_target"]) for r in rows])
w = np.log([float(r["wd"]) for r in rows])
start = np.array([bool(r["saturate_step"]) for r in rows])
seed = np.array([int(r["seed"]) for r in rows])
event = np.array([bool(r["delay"]) for r in rows])
y = np.log([max(1, int(r["delay"]) if r["delay"] else
                int(r["max_steps_used"] or r["step_count"])-int(r["saturate_step"] or 0))
            for r in rows])
assert sum(~start) == 8 and np.all(s[~start] == .95) and not event[s == .95].any()
X = np.stack([a for g in groups for a in (s == g, w * (s == g))], axis=1)
base = s != .95
allrows = np.ones(len(s), dtype=bool)
print("Sparsity   total   started   delays")
for g in groups:
    print(f"{g:8.2f} {sum(s==g):7d} {sum(start & (s==g)):9d} {sum(event & (s==g)):8d}")

def objective(t, family, weights):
    mat = X[:, :len(t)-1]
    scale = np.exp(t[-1])
    z = (y - mat @ t[:-1]) / scale
    if family == "lognormal":
        density = -.5 * (np.log(2*np.pi) + z*z)
        survivor = log_ndtr(-z)
        derivative = np.where(event, -z, -np.exp(density-survivor))
    elif family == "loglogistic":
        survivor = -np.logaddexp(0, z)
        density = z + 2*survivor
        derivative = event.astype(float) - (1+event.astype(float))*expit(z)
    else:
        survivor = -np.exp(np.minimum(z, 100))
        density = z + survivor
        derivative = event.astype(float) + survivor*(z < 100)
    ll = np.where(event, density-y-t[-1], survivor)
    gradient = np.r_[mat.T @ (weights*derivative) / scale, weights @ (event+z*derivative)]
    return -(weights @ ll), gradient

def fit(family, weights, initial=None):
    include_last = np.any(weights[s == .95])
    init = [7.5, -1.] * 3 + ([17., 0] if include_last else [])
    starts = [init + [np.log(k)] for k in (.4, .9)]
    if initial is not None:
        starts.append(initial)
    results = []
    for guess in starts:
        result = minimize(objective, guess, args=(family, weights), jac=True,
                          method="L-BFGS-B", bounds=[(-30,30)]*len(init)+[(-2.5,5)],
                          options={"ftol":1e-14,"gtol":1e-8,"maxiter":1500,"maxls":80})
        if result.success and np.isfinite(result.fun):
            results.append(result)
    if not results:
        raise ArithmeticError("No converged fit")
    t = min(results, key=lambda r:r.fun).x
    if np.any(abs(t[:6]) > 29.999) or not -2.499 < t[-1] < 4.999:
        raise ArithmeticError("Boundary solution in an event-bearing group or scale")
    return t

def crossings(t):
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        roots = np.exp((t[0] - t[[2,4]])/(t[[3,5]]-t[1]))
    return np.where(np.isfinite(roots) & (roots>0), roots, np.nan)

counts = Counter(tuple(np.bincount(draw, minlength=5)) for draw in product(range(5),repeat=5))
assert len(counts)==126 and sum(counts.values())==3125
for family in ("lognormal","loglogistic","weibull"):
    print("\n"+family)
    t0 = np.array([7.5,-1.]*3+[0.])
    grad_error = check_grad(lambda t: objective(t,family,base)[0],
                            lambda t: objective(t,family,base)[1], t0)
    if grad_error > .005:
        raise ArithmeticError("Derivative check failed")
    for name,subset in (("Original",allrows),("Recorded start",start),("Event-bearing groups",base)):
        t = fit(family, subset.astype(float))
        print(f"  {name} (n={sum(subset)})", *(f"{r:.6f}" for r in crossings(t)))
    leave = np.stack([crossings(fit(family,(base & (seed!=k)).astype(float),t)) for k in range(5)])
    draws = []
    failures = Counter()
    for count, repeats in counts.items():
        weights = base*np.asarray(count,dtype=float)[seed]
        try:
            draw = fit(family,weights,t)
        except ArithmeticError as error:
            failures[str(error)] += repeats
            print("  Excluded multiplicities", tuple(map(int, count)), "ordered draws", repeats, str(error))
            continue
        draws.extend([crossings(draw)]*repeats)
    for j, group in enumerate((50,80)):
        data = np.array(draws)[:,j]
        valid = data[np.isfinite(data)]
        lower,upper = np.quantile(valid,[.025,.975],method="inverted_cdf")
        print(f"  {group}% omit one label {leave[:,j].min():.6f} to {leave[:,j].max():.6f},"
              f" percentiles {lower:.6f} to {upper:.6f}, below .1 {sum(valid<.1)},"
              f" above 1 {sum(valid>1)}, undefined {len(data)-len(valid)}")
    print(f"  126 weight vectors, {len(draws)} successful draws, {sum(failures.values())} excluded draws")
