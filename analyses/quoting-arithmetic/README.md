# Which arithmetic problems improved in both rounds?

Bentley Moon · 17 December 2026 · Exploratory analysis of the [archived preprint and replies](https://doi.org/10.5281/zenodo.25316618)

The study used the same 60 arithmetic problems in two rounds of training. Each round used three different random seeds. Quoting helped Qwen on 28 problems in the first round and 27 in the second. **Only 18 problems improved in both rounds.** For SmolLM the corresponding counts were 31, 30 and 28.

A problem counts as improved in a round if the model solved it more often across the three seeds with quoting than without. A tie means the two formats got the same number right. They could both have failed.

| Model | Improved in both rounds | Improved in one, tied in the other | Tied in both | Worse in one, tied in the other | Reversed direction | Worse in both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5-1.5B | 18 | 18 | 21 | 2 | 1 | 0 |
| SmolLM-1.7B | 28 | 5 | 24 | 3 | 0 | 0 |

### What changed for individual replies?

Each comparison matches the model, problem and seed label. The two formats use the same training token budget. The number of training examples can differ because quoting takes more tokens.

| Model | Both correct | Only quoted correct | Only unquoted correct | Both wrong | Net gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5-1.5B | 227 | 101 | 6 | 26 | 95 / 360 |
| SmolLM-1.7B | 27 | 151 | 5 | 177 | 146 / 360 |

Removing one seed at a time left Qwen with 75 to 81 extra correct answers out of 300 and SmolLM with 119 to 125. Removing one problem at a time left Qwen with 89 to 97 extra correct answers out of 354 and SmolLM with 140 to 147. These ranges show the effect of dropping one seed or problem. They are not confidence intervals.

Both rounds used the same questions. A repeated gain on one question gives no estimate of how often quoting helps on a new task. The comparison also leaves open why quoting helped. In a separate test, quoted Qwen followed a misleading note in 114 of 120 replies.

### Reproduce the counts

Download [version 1.1.0](https://zenodo.org/records/25316618) and extract the ZIP. Use the directory containing its original `MANIFEST.json`. The current development branch has an updated citation and a different manifest. With Python 3 and the standard library, run

```sh
python paired_check.py /path/to/extracted-release results
```

The script verifies the archive hashes, regenerates the 60 questions, reads the final answers from 1,440 stored solve replies and checks all scores against the saved values. It stops if a pair is missing or a total disagrees. Compare the two files it writes with [pairs.csv](pairs.csv) and [results.json](results.json). The latter uses `+`, `=` and `-` for improvement, tie and loss in each round. In the paired counts, the first digit records unquoted correctness and the second quoted correctness.

The [analysis plan](plan.md) was written after the aggregate results were known. This follow-up uses the held-out six-step arithmetic family at the 400,000-token budget. It uses no new training runs. The text and derived scores are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [script](paired_check.py) uses the [MIT license](LICENSE).
