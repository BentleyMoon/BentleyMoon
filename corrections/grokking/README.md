# The weight decay at which sparse and dense models cross depends on the delay model

Correction · 16 December 2026 · [Original working paper, version 1](https://doi.org/10.5281/zenodo.20025255)

The original paper placed the crossover near a weight decay of 0.3. That single estimate is withdrawn. A denser grid and a comparison of three statistical models do not support a single value. For 50% sparsity, the fitted delay curve crossed the dense curve at 0.382 under a log-normal model and 0.704 under a Weibull model. These are fitted intersections between sampled settings. The experiment does not establish a universal threshold.

## How the runs were scored

The first study used three weight-decay values and three seeds. The expanded study tested addition modulo 97 on nine values (0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.45, 0.60 and 1.00), four target sparsities and five seeds per combination. Across 180 runs, 112 had a recorded delay. The 68 remaining runs contribute time under observation to the fit.

| Target sparsity | Runs with a delay | Right-censored |
|---|---:|---:|
| Dense | 35 / 45 | 10 |
| 50% | 41 / 45 | 4 |
| 80% | 36 / 45 | 9 |
| 95% | 0 / 45 | 45 |

Delay is the number of steps between training accuracy first exceeding 99% and validation accuracy first exceeding 99% at a recorded evaluation. The original analysis floors delay at one step before taking logs. For a run without a measured delay it uses the remaining training budget after the training threshold. Eight runs never recorded that threshold. For these the analysis uses the full budget. This convention assigns time to an interval whose start was unobserved. Its sensitivity remains open.

## Results from saved runs

The three accelerated failure time models use separate intercepts and slopes for log weight decay at each sparsity and a common scale within each family. The intersection equates the two fitted log-time locations. No crossing is estimated for 95% sparsity because no delay was observed.

| Distribution | Negative log likelihood | 50% vs dense | 80% vs dense |
|---|---:|---:|---:|
| Log-normal | 1035.49 | 0.382 | 0.420 |
| Log-logistic | 1025.66 | 0.456 | 0.508 |
| Weibull | 1013.40 | 0.704 | 0.814 |

The Weibull fit has the lowest in-sample loss. In the original sensitivity analysis, its 95% bootstrap intervals were 0.450–2.526 and 0.628–1.400, respectively. Both extend beyond the largest tested weight decay of 1.00. The corresponding log-normal intervals were 0.293–0.510 and 0.380–0.477. Those intervals come from the May analysis. The December check independently refit the point estimates using the same records. It did not rerun the bootstrap or train any models.

## Reproduce the comparison

With Python, NumPy and SciPy installed, run `python refit.py` in this directory. `requirements.txt` records the numerical library versions used. The script checks the grid and delay arithmetic, fits each family from two starting scales and compares the estimates with the saved analysis. `verified.txt` contains the output. `runs.csv` contains the columns used for the fit, the recorded steps and a SHA-256 identifier for each original run file. Empty cells mean no recorded value. The last column identifies the original JSON, not the CSV row. `SHA256SUMS.txt` covers this extract.

## Scope and related work

The [norm-separation delay study](https://arxiv.org/abs/2603.13331) examines mechanisms that set the time to generalization. [Grokking on the Weight-Decay Clock](https://arxiv.org/abs/2607.23967) studies relaxation under weight decay in linear models. This comparison concerns the dependence of estimated intersections on the assumed delay distribution in a single modular arithmetic setup. It supplies no independent replication of either mechanism.


## Attribution

The run measurements are from Bentley Moon’s expanded study of sparsity and grokking delay. This extract contains the columns used for the correction. The [original paper](https://doi.org/10.5281/zenodo.20025255) describes the earlier grid. The text and data use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The fitting script uses the [MIT license](LICENSE).
