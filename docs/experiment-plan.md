# Experiment plan

> Draft. This plan describes the intended design; no results have been collected yet.

## Research question
Does increasing CI/CD pipeline automation (automated testing, automated deployment, automated rollback) improve DORA metrics for containerized workloads on Kubernetes?

## Hypotheses
- **H1:** Higher automation reduces lead time for changes.
- **H2:** Higher automation increases deployment frequency.
- **H3:** Automated testing reduces change failure rate.
- **H4:** Automated rollback reduces time to restore service.

## Design
A controlled comparison of three pipeline conditions (`baseline`, `partial`, `full`) applied to the same sample workload (`app/`) and the same cluster configuration.

| Condition | Tests | Deploy | Rollback |
|-----------|-------|--------|----------|
| baseline | manual | manual | manual |
| partial | automated | manual | manual |
| full | automated | automated | automated |

## Procedure
1. Prepare a series of small, comparable changes (a mix of passing changes and deliberately faulty ones, for example a failing health check) and apply the same series under each condition.
2. For every change, record `commit_time`, `deploy_time`, `status`, and (if failed) `restore_time` in `data/events.csv`.
3. Collect supporting observability data from Prometheus (or CloudWatch).
4. Compute metrics per condition with `scripts/dora_metrics.py`.
5. Compare conditions and report effect sizes with the raw data.

## Measurement notes
- Manual steps are timed with a stopwatch protocol and logged consistently.
- Timestamps are recorded in UTC.
- Medians are used for lead time and restore time to limit the effect of outliers.

## Threats to validity
- A small sample workload may not represent production systems.
- Manual timings depend on the operator.
- Deliberately injected faults may not match real failure distributions.
- Results from a single cluster setup may not generalize.

## Roadmap
- [ ] Define and publish the fault-injection scenarios
- [ ] Run the first full experiment series and publish the raw data
- [ ] Add a Prometheus/Grafana dashboard for the four metrics
- [ ] Add a canary or blue/green condition
- [ ] Tag a first release (`v0.1.0`)
