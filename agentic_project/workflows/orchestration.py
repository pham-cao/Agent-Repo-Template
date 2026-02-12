# ============================================================
# Orchestration - Agent coordination and execution pipeline
# ============================================================

import logging
from typing import Any, Dict, List, Optional, Type
from agents.base_agent import BaseAgent
from agents.roles import Role, get_role


logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Orchestrates multiple agents to complete complex tasks.
    Manages agent lifecycle, task routing, and result aggregation.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.agents: Dict[str, BaseAgent] = {}
        self.execution_log: List[Dict[str, Any]] = []
        self.logger = logging.getLogger(self.__class__.__name__)

    def register_agent(
        self, name: str, agent: BaseAgent, role: Optional[Role] = None
    ) -> None:
        """
        Register an agent with the orchestrator.

        Args:
            name: Unique agent identifier.
            agent: Agent instance.
            role: Optional role assignment.
        """
        self.agents[name] = agent
        if role:
            agent._role = role
        self.logger.info(f"Agent registered: {name} ({agent.__class__.__name__})")

    def route_task(
        self, task: str, agent_name: Optional[str] = None, **kwargs
    ) -> Dict[str, Any]:
        """
        Route a task to the appropriate agent.

        Args:
            task: The task to execute.
            agent_name: Optional specific agent name. Auto-routes if not provided.
            **kwargs: Additional arguments.

        Returns:
            Task execution result.
        """
        if agent_name:
            if agent_name not in self.agents:
                raise ValueError(
                    f"Agent '{agent_name}' not found. Available: {list(self.agents.keys())}"
                )
            agent = self.agents[agent_name]
        else:
            agent = self._auto_route(task)

        self.logger.info(f"Routing task to: {agent.__class__.__name__}")

        try:
            result = agent.run(task, **kwargs)
            self._log_execution(agent, task, result, status="success")
            return {
                "status": "success",
                "agent": agent.__class__.__name__,
                "result": result,
            }
        except Exception as e:
            self.logger.error(f"Task execution failed: {e}")
            self._log_execution(agent, task, str(e), status="error")
            return {
                "status": "error",
                "agent": agent.__class__.__name__,
                "error": str(e),
            }

    def run_pipeline(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Execute a sequence of tasks in order.

        Args:
            tasks: List of task dicts with 'task', 'agent' (optional), and extra kwargs.

        Returns:
            List of results for each task.
        """
        results = []
        context = {}

        for i, task_def in enumerate(tasks):
            self.logger.info(f"Pipeline step {i + 1}/{len(tasks)}")
            task = task_def.get("task", "")
            agent_name = task_def.get("agent")

            # Pass previous results as context
            kwargs = {k: v for k, v in task_def.items() if k not in ("task", "agent")}
            kwargs["pipeline_context"] = context

            result = self.route_task(task, agent_name=agent_name, **kwargs)
            results.append(result)

            # Update context for next step
            context[f"step_{i}"] = result

        return results

    def _auto_route(self, task: str) -> BaseAgent:
        """
        Automatically route a task to the best agent based on task content.

        Args:
            task: Task description.

        Returns:
            Selected agent instance.
        """
        task_lower = task.lower()

        # Simple keyword-based routing
        routing_keywords = {
            "research": ["search", "find", "research", "analyze", "investigate"],
            "code": ["code", "implement", "debug", "fix", "program", "write code"],
        }

        for agent_name, keywords in routing_keywords.items():
            if any(kw in task_lower for kw in keywords):
                if agent_name in self.agents:
                    return self.agents[agent_name]

        # Default to first available agent
        if self.agents:
            return next(iter(self.agents.values()))

        raise RuntimeError("No agents registered with the orchestrator.")

    def _log_execution(
        self, agent: BaseAgent, task: str, result: Any, status: str
    ) -> None:
        """Log a task execution for observability."""
        self.execution_log.append(
            {
                "agent": agent.__class__.__name__,
                "task": task,
                "status": status,
                "result_summary": str(result)[:200],
            }
        )

    def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get the execution history log."""
        return self.execution_log
