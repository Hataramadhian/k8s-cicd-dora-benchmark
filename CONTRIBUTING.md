# Contributing

Thanks for your interest! This project is early-stage and contributions of any size are welcome.

## Good first contributions
- Improve the docs or fix typos
- Add a new metric or a CSV validation check in `scripts/dora_metrics.py` (with tests)
- Add a Prometheus/Grafana dashboard for the DORA metrics
- Port the sample workload to another language
- Add a pipeline condition (for example canary or blue/green rollout)

## Workflow
1. Fork the repo and create a branch.
2. Install dev dependencies: `pip install -r requirements-dev.txt`
3. Run the tests: `pytest -q`
4. Open a pull request describing what you changed and why.

Please keep experiment results reproducible: document any change that affects how a metric is measured.
