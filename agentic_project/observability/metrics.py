# ============================================================
# Metrics - Performance metrics collection
# ============================================================

import time
import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from collections import defaultdict


logger = logging.getLogger(__name__)


@dataclass
class MetricPoint:
    """A single metric data point."""

    name: str
    value: float
    timestamp: float
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """
    Collects and manages performance metrics for the agent system.
    Tracks counters, gauges, and histograms.
    """

    def __init__(self):
        self._counters: Dict[str, float] = defaultdict(float)
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, List[float]] = defaultdict(list)
        self._timers: Dict[str, float] = {}
        self._data_points: List[MetricPoint] = []

    # --- Counters ---

    def increment(
        self, name: str, value: float = 1.0, labels: Optional[Dict] = None
    ) -> None:
        """Increment a counter metric."""
        key = self._make_key(name, labels)
        self._counters[key] += value
        self._record(name, self._counters[key], labels)

    def get_counter(self, name: str, labels: Optional[Dict] = None) -> float:
        """Get the current value of a counter."""
        key = self._make_key(name, labels)
        return self._counters.get(key, 0.0)

    # --- Gauges ---

    def set_gauge(self, name: str, value: float, labels: Optional[Dict] = None) -> None:
        """Set a gauge metric to a specific value."""
        key = self._make_key(name, labels)
        self._gauges[key] = value
        self._record(name, value, labels)

    def get_gauge(self, name: str, labels: Optional[Dict] = None) -> float:
        """Get the current value of a gauge."""
        key = self._make_key(name, labels)
        return self._gauges.get(key, 0.0)

    # --- Histograms ---

    def observe(self, name: str, value: float, labels: Optional[Dict] = None) -> None:
        """Add an observation to a histogram."""
        key = self._make_key(name, labels)
        self._histograms[key].append(value)
        self._record(name, value, labels)

    def get_histogram_stats(
        self, name: str, labels: Optional[Dict] = None
    ) -> Dict[str, float]:
        """Get statistics for a histogram."""
        key = self._make_key(name, labels)
        values = self._histograms.get(key, [])
        if not values:
            return {"count": 0, "sum": 0.0, "avg": 0.0, "min": 0.0, "max": 0.0}

        return {
            "count": len(values),
            "sum": sum(values),
            "avg": sum(values) / len(values),
            "min": min(values),
            "max": max(values),
        }

    # --- Timers ---

    def start_timer(self, name: str) -> None:
        """Start a timer."""
        self._timers[name] = time.time()

    def stop_timer(self, name: str, labels: Optional[Dict] = None) -> float:
        """Stop a timer and record the duration."""
        if name not in self._timers:
            raise ValueError(f"Timer '{name}' was not started.")
        duration = time.time() - self._timers.pop(name)
        self.observe(f"{name}_duration_seconds", duration, labels)
        return duration

    # --- Reporting ---

    def get_all_metrics(self) -> Dict[str, Any]:
        """Get a summary of all collected metrics."""
        return {
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "histograms": {k: self.get_histogram_stats(k) for k in self._histograms},
        }

    def reset(self) -> None:
        """Reset all metrics."""
        self._counters.clear()
        self._gauges.clear()
        self._histograms.clear()
        self._timers.clear()
        self._data_points.clear()

    # --- Internal ---

    def _make_key(self, name: str, labels: Optional[Dict] = None) -> str:
        """Create a unique key from name and labels."""
        if labels:
            label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
            return f"{name}{{{label_str}}}"
        return name

    def _record(self, name: str, value: float, labels: Optional[Dict] = None) -> None:
        """Record a data point."""
        self._data_points.append(
            MetricPoint(
                name=name, value=value, timestamp=time.time(), labels=labels or {}
            )
        )


# Global metrics collector
metrics = MetricsCollector()
