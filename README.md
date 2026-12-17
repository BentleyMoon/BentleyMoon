# Bentley Moon

Independent researcher in Seattle. These studies ask when a model can check another model’s answer and what happens when the check is wrong.

[Research](https://bentleymoon.com/research/) · [Corrections](https://bentleymoon.com/research/checking-ai/evidence/) · [ORCID](https://orcid.org/0009-0003-0053-1661) · [Futurism Institute](https://futurisminstitute.org/) · [Contact](https://bentleymoon.com/write/)

## When does quoting an instruction help?

On synthetic arithmetic problems with unfamiliar operations, Qwen2.5-1.5B solved 63% without quotes and 91% when trained to quote the instruction beside each step. The comparison used three training seeds. In a separate test the quoted model followed a misleading note in 114 of 120 replies.

[Read the preprint](https://github.com/BentleyMoon/quoting-preprint/blob/main/paper.md) · [Cite version 1.1.0](https://doi.org/10.5281/zenodo.25316618) · [Inspect the saved replies](https://github.com/BentleyMoon/quoting-preprint/tree/main/replies)

To check the results offline, run `python reproduce.py check` in [quoting-preprint](https://github.com/BentleyMoon/quoting-preprint). It uses the Python standard library. The check re-scores 34,195 of 34,200 solve replies from text. The paper shows how much the five clipped word-editing replies could change the result.

[Which problems improved in both rounds?](https://github.com/BentleyMoon/BentleyMoon/tree/main/analyses/quoting-arithmetic) An exploratory check compares the same 60 problems across six training seeds.

## Research code and data

| Question | Evidence |
| --- | --- |
| Should a forecaster switch to a checker’s answer when the two disagree? | [Simulated forecasts and response rules](https://doi.org/10.5281/zenodo.24146006) |
| Does a model act on a misleading instruction it can recognize? | [Three-model study](https://github.com/BentleyMoon/frontier-repro) · [Archived release](https://doi.org/10.5281/zenodo.22904020) |
| How were the checks scored, and which results were withdrawn? | [Grading code, registered designs and corrections](https://github.com/BentleyMoon/verifier-instruments) |
| What happens to recall on longer lists after changing attention scores? | [Working paper and saved runs](https://github.com/BentleyMoon/learnable-curvature) · [Archived software](https://doi.org/10.5281/zenodo.24710474) |

## Correction to the grokking study

The original paper placed the crossover between sparse and dense models near a weight decay of 0.3. With 180 runs, the estimate at 50% sparsity ranged from 0.382 to 0.704 depending on the statistical model. Excluding the eight runs with no recorded start time left the estimates unchanged to six decimal places. [Correction, data and fitting code](https://github.com/BentleyMoon/BentleyMoon/tree/main/corrections/grokking) · [Archived correction](https://doi.org/10.5281/zenodo.25316682) · [Original paper](https://doi.org/10.5281/zenodo.20025255)

## Software

- [Between the Atoms of Consciousness](https://bentleymoon.github.io/atomsofconsciousness/) lets readers change the parameters of a simulated network and compare its performance on 12 tasks. [Source and benchmark data](https://github.com/BentleyMoon/atomsofconsciousness)
- [Values Commons](https://valuescommons.org/) ranks everyday choices using weights the reader sets. [Current formats](https://valuescommons.org/standard/) · [Source repository](https://github.com/BentleyMoon/conscious-consuming)
- [Lattice Commit](https://github.com/BentleyMoon/lattice-commit) keeps intermediate code changes when tests improve. [Python package](https://pypi.org/project/lattice-commit/)
- [Governor](https://github.com/BentleyMoon/governor) routes requests by workload. The cost estimates use simulated pricing and one person’s ratings.

[More projects and films](https://bentleymoon.com/projects/)
