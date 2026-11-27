# Experiments

One folder per experiment, named `YYYY-MM-DD-short-description/`, holding the
notebook or script, its configuration and a short `RESULTS.md`.

Every experiment records:

* the question it answers
* the dataset and its version
* the code version (commit ID) and the configuration used
* the random seed (see `configs/model.yaml`)
* the results, including negative ones, and the decision they led to

Experiment tracking tools such as MLflow (in the `ml` extra) can replace
manual records once the project runs many experiments. Promote code that
proves useful into `src/`, with tests.
