"""Minimal sample service used as the deployment target in the benchmark.

It exposes /, /health and /metrics (Prometheus format) so that every pipeline
condition deploys the same workload and can be observed the same way.
"""
import os
import time

from flask import Flask, Response, jsonify
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)

VERSION = os.getenv("APP_VERSION", "dev")

REQUESTS = Counter("app_requests_total", "Total HTTP requests", ["endpoint"])
LATENCY = Histogram("app_request_latency_seconds", "Request latency", ["endpoint"])


@app.route("/")
def index():
    start = time.perf_counter()
    REQUESTS.labels("/").inc()
    body = jsonify(service="dora-benchmark-app", version=VERSION)
    LATENCY.labels("/").observe(time.perf_counter() - start)
    return body


@app.route("/health")
def health():
    REQUESTS.labels("/health").inc()
    return jsonify(status="ok")


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
