# Working together

Use the [integration contract](docs/INTEGRATION.md) to connect decoded bit arrays
to the evaluator. Keep transmitter, channel, receiver and evaluation work in
separate modules so each technical contribution can be inspected and tested.

Before proposing a change, run:

```bash
python src/verify_evaluation.py
python src/run_experiments.py --output-dir artifacts/latest
```

For changes to the model, include the parameter definitions and explain which
reference comparisons remain valid. Update the relevant documentation and save
raw counts alongside any new figures. Use a descriptive branch and pull request
for changes that affect another member’s module.

`results/` and `figures/` hold a curated reference snapshot. Use `artifacts/` for
local runs. Update the reference snapshot deliberately, keeping its manifest and
figures together. Do not commit virtual environments, credentials, personal
working files, or generated Python caches.
