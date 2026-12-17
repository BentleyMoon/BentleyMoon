# How many held-out problems benefited from quoting?

Exploratory analysis plan, 17 December 2026. The aggregate results in the archived preprint were known when writing this plan. This analysis is a follow-up using the same responses.

Use the 400,000-token arithmetic comparison with both models and both three-seed blocks. For each model, match the two formats by problem index and seed label. Recover the last integer answer from every stored solve response and compare with a regenerated answer. Require agreement with every stored score, distinct questions, complete pairs, all six seeds per problem and agreement with the four published totals. Stop on a mismatch.

For each problem count the gain in correct answers with quoting, separately on the first three seeds, the next three and all six. Count gains, ties and losses. Tabulate where both three-seed blocks favor quoting on the same problem, where both favor the baseline and where the signs differ. Keep ties separate. For each model also report the range of overall gains after leaving out one seed and after leaving out one problem. These are descriptive sensitivity checks, with no claim of independence, inference to other tasks or mechanism. Do not extrapolate to misleading notes or word editing.
