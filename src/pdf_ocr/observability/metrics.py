"""Prometheus metrics helpers."""

from __future__ import annotations

from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram

from ..settings import Settings


class MetricsRegistry:
    """Collection of metrics used by the service."""

    def __init__(self, settings: Settings) -> None:
        namespace = settings.metrics_namespace
        self.registry = CollectorRegistry()
        self.requests_total = Counter(
            "requests_total",
            "HTTP requests processed by the API",
            namespace=namespace,
            labelnames=("endpoint", "method", "status"),
            registry=self.registry,
        )
        self.queue_depth = Gauge(
            "queue_depth",
            "Number of jobs waiting in the queue",
            namespace=namespace,
            registry=self.registry,
        )
        self.job_latency_seconds = Histogram(
            "job_latency_seconds",
            "Time taken to complete a job",
            namespace=namespace,
            buckets=(1, 5, 10, 30, 60, 120, 300, 600),
            registry=self.registry,
        )
        self.pages_processed_total = Counter(
            "pages_processed_total",
            "Number of pages processed by the OCR worker",
            namespace=namespace,
            labelnames=("quality",),
            registry=self.registry,
        )
        self.fallback_pages_total = Counter(
            "fallback_pages_total",
            "Pages that required fallback OCR",
            namespace=namespace,
            registry=self.registry,
        )


__all__ = ["MetricsRegistry"]
