# Evaluations

Evidence that models, prompts and retrieval meet their targets.

| Folder | Holds |
|---|---|
| `datasets/` | Evaluation sets: questions or inputs with expected answers (ignored by git) |
| `benchmarks/` | Benchmark definitions: which dataset, which metrics, which thresholds |
| `reports/` | Results of each evaluation run, committed so changes can be compared |

Every report should record the model version, prompt version, dataset
version and random seed, so the result can be reproduced.
