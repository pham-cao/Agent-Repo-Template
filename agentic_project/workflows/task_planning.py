# ============================================================
# Task Planning - Break down complex tasks into steps
# ============================================================

import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum


class TaskStatus(Enum):
    """Status of a planned task."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


@dataclass
class TaskStep:
    """A single step in a task plan."""

    id: int
    description: str
    agent_type: str  # Which agent should handle this
    status: TaskStatus = TaskStatus.PENDING
    dependencies: List[int] = field(default_factory=list)
    result: Optional[Any] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def is_ready(self, completed_ids: set) -> bool:
        """Check if all dependencies are satisfied."""
        return all(dep_id in completed_ids for dep_id in self.dependencies)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "description": self.description,
            "agent_type": self.agent_type,
            "status": self.status.value,
            "dependencies": self.dependencies,
        }


class TaskPlanner:
    """
    Breaks down complex tasks into executable steps.
    Manages task dependencies and execution ordering.
    """

    def __init__(self):
        self.steps: List[TaskStep] = []
        self.logger = logging.getLogger(self.__class__.__name__)

    def create_plan(self, task: str, subtasks: List[Dict[str, Any]]) -> List[TaskStep]:
        """
        Create an execution plan from a high-level task.

        Args:
            task: The main task description.
            subtasks: List of subtask definitions with 'description',
                      'agent_type', and optional 'dependencies'.

        Returns:
            List of TaskStep objects forming the plan.
        """
        self.steps.clear()
        self.logger.info(f"Creating plan for: {task}")

        for i, subtask in enumerate(subtasks):
            step = TaskStep(
                id=i,
                description=subtask.get("description", ""),
                agent_type=subtask.get("agent_type", "base"),
                dependencies=subtask.get("dependencies", []),
                metadata=subtask.get("metadata", {}),
            )
            self.steps.append(step)

        self.logger.info(f"Plan created with {len(self.steps)} steps.")
        return self.steps

    def get_next_steps(self) -> List[TaskStep]:
        """
        Get the next executable steps (all dependencies met).

        Returns:
            List of steps ready to execute.
        """
        completed_ids = {
            step.id for step in self.steps if step.status == TaskStatus.COMPLETED
        }
        return [
            step
            for step in self.steps
            if step.status == TaskStatus.PENDING and step.is_ready(completed_ids)
        ]

    def mark_completed(self, step_id: int, result: Any = None) -> None:
        """Mark a step as completed."""
        for step in self.steps:
            if step.id == step_id:
                step.status = TaskStatus.COMPLETED
                step.result = result
                self.logger.info(f"Step {step_id} completed.")
                return
        raise ValueError(f"Step {step_id} not found.")

    def mark_failed(self, step_id: int, error: str = "") -> None:
        """Mark a step as failed."""
        for step in self.steps:
            if step.id == step_id:
                step.status = TaskStatus.FAILED
                step.result = {"error": error}
                self.logger.warning(f"Step {step_id} failed: {error}")
                return
        raise ValueError(f"Step {step_id} not found.")

    def get_plan_summary(self) -> Dict[str, Any]:
        """Get a summary of the current plan."""
        status_counts = {}
        for step in self.steps:
            status = step.status.value
            status_counts[status] = status_counts.get(status, 0) + 1

        return {
            "total_steps": len(self.steps),
            "status_breakdown": status_counts,
            "steps": [step.to_dict() for step in self.steps],
        }

    def is_complete(self) -> bool:
        """Check if all steps are completed."""
        return all(step.status == TaskStatus.COMPLETED for step in self.steps)

    def has_failures(self) -> bool:
        """Check if any steps have failed."""
        return any(step.status == TaskStatus.FAILED for step in self.steps)
