# k8s-cicd-dora-benchmark

An open, reproducible benchmark for measuring how **CI/CD pipeline automation** affects **software delivery performance** of containerized workloads on **Kubernetes**, using the four **DORA metrics**.

> **Status: early-stage.** The pipelines, sample workload, manifests and metric calculator are in place. Experiment runs and results have **not** been collected yet; they will be published in this repository when available.

## Why this exists

Many teams adopt CI/CD automation without measuring its effect on delivery performance, and much of the available guidance is vendor-driven rather than empirical. This project provides a small, controlled setup so that anyone (students, small engineering teams) can compare pipeline conditions on the same workload and measure the difference themselves.

It was started as part of a master's research project in DevOps & Cloud Computing Management.

## What is in the repo

| Path | Purpose |
|------|---------|
| `app/` | Minimal Flask service (`/`, `/health`, `/metrics`) used as the identical workload for every condition |
| `Dockerfile` | Container image for the service |
| `k8s/` | Kubernetes Deployment (rolling update, probes, Prometheus annotations) and Service |
| `.github/workflows/baseline.yml` | Condition 1: manual baseline (build only) |
| `.github/workflows/partial.yml` | Condition 2: tests gate the image build; deploy stays manual |
| `.github/workflows/full.yml` | Condition 3: test, build, deploy, smoke test, automatic rollback |
| `.github/workflows/dora-metrics.yml` | Recomputes metrics from the event data |
| `scripts/dora_metrics.py` | Computes the four DORA metrics per condition from a CSV |
| `data/` | Event data (`sample_events.csv` is a format example only, not real results) |
| `docs/experiment-plan.md` | Hypotheses, design, measurement method and threats to validity |

## The three pipeline conditions

1. **Baseline (manual):** the pipeline builds an image; testing and deployment are manual.
2. **Partial automation:** automated tests must pass before the image is built; deployment is still manual.
3. **Full automation:** tests, build, deployment to Kubernetes, smoke test, and automatic rollback if verification fails.

## DORA metrics

| Metric | How this repo computes it |
|--------|---------------------------|
| Deployment frequency | deployments per day over the observed window |
| Lead time for changes | median hours from commit to deployment |
| Change failure rate | failed deployments / total deployments |
| Time to restore service | median minutes from a failed deployment to restoration |

## Quick start

```bash
# 1. Run the tests
pip install -r requirements-dev.txt
pytest -q

# 2. Run the sample service locally
python app/main.py        # http://localhost:8080/health

# 3. Build the image
docker build -t dora-benchmark-app .

# 4. Compute metrics from the example data
python scripts/dora_metrics.py data/sample_events.csv
```

### Deploying with the full-automation workflow
1. Create a Kubernetes cluster (a local `kind`/`minikube` cluster or a managed one).
2. Replace `OWNER` in `k8s/deployment.yaml` with your GitHub username.
3. Add a repository secret `KUBE_CONFIG` containing your base64-encoded kubeconfig:
   `base64 -w0 ~/.kube/config`
4. Run the `full-automation` workflow. If `KUBE_CONFIG` is not set, the deploy steps are skipped.

> Note: the cluster must be reachable from GitHub-hosted runners, or you can use a self-hosted runner.

## Data format

`data/events.csv` uses the columns `condition, commit_time, deploy_time, status, restore_time` (ISO-8601, UTC). See `scripts/dora_metrics.py` for details.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the roadmap in [docs/experiment-plan.md](docs/experiment-plan.md).

## License

MIT. See [LICENSE](LICENSE).
