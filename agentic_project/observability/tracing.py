# ============================================================
# Tracing - Distributed tracing for agent operations
# ============================================================

import time
import uuid
import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from contextlib import contextmanager


logger = logging.getLogger(__name__)


@dataclass
class Span:
    """Represents a single traced operation."""

    trace_id: str
    span_id: str
    name: str
    start_time: float
    end_time: Optional[float] = None
    parent_span_id: Optional[str] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[Dict[str, Any]] = field(default_factory=list)
    status: str = "OK"

    @property
    def duration_ms(self) -> Optional[float]:
        """Duration in milliseconds."""
        if self.end_time is None:
            return None
        return (self.end_time - self.start_time) * 1000

    def add_event(self, name: str, attributes: Optional[Dict] = None) -> None:
        """Add an event to this span."""
        self.events.append(
            {
                "name": name,
                "timestamp": time.time(),
                "attributes": attributes or {},
            }
        )

    def set_attribute(self, key: str, value: Any) -> None:
        """Set an attribute on this span."""
        self.attributes[key] = value

    def to_dict(self) -> Dict[str, Any]:
        """Serialize span to dictionary."""
        return {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "name": self.name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_ms": self.duration_ms,
            "parent_span_id": self.parent_span_id,
            "attributes": self.attributes,
            "events": self.events,
            "status": self.status,
        }


class Tracer:
    """
    Simple tracing system for agent operations.
    Tracks execution flow across agents and tools.
    """

    def __init__(self, service_name: str = "agentic-system"):
        self.service_name = service_name
        self.spans: List[Span] = []
        self._active_span: Optional[Span] = None

    @contextmanager
    def start_span(self, name: str, attributes: Optional[Dict] = None):
        """
        Context manager to create and manage a trace span.

        Usage:
            with tracer.start_span("agent.execute") as span:
                span.set_attribute("agent", "ResearchAgent")
                # ... do work ...
        """
        trace_id = (
            self._active_span.trace_id if self._active_span else str(uuid.uuid4())
        )
        parent_id = self._active_span.span_id if self._active_span else None

        span = Span(
            trace_id=trace_id,
            span_id=str(uuid.uuid4()),
            name=name,
            start_time=time.time(),
            parent_span_id=parent_id,
            attributes=attributes or {},
        )
        span.set_attribute("service.name", self.service_name)

        previous_span = self._active_span
        self._active_span = span

        try:
            yield span
            span.status = "OK"
        except Exception as e:
            span.status = "ERROR"
            span.set_attribute("error.message", str(e))
            raise
        finally:
            span.end_time = time.time()
            self.spans.append(span)
            self._active_span = previous_span
            logger.debug(f"Span completed: {name} ({span.duration_ms:.2f}ms)")

    def get_traces(self) -> List[Dict[str, Any]]:
        """Get all recorded spans."""
        return [span.to_dict() for span in self.spans]

    def clear(self) -> None:
        """Clear all recorded spans."""
        self.spans.clear()


# Global tracer instance
tracer = Tracer()
