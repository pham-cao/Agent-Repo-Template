# ============================================================
# Base Agent - Core agent with common capabilities
# ============================================================

import yaml
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class BaseAgent(ABC):
    """
    Base class for all agents in the system.
    Provides common capabilities such as configuration loading,
    memory management, and tool execution.
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = self._load_config(config_path)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.memory: List[Dict[str, Any]] = []
        self.tools: Dict[str, Any] = {}
        self._setup()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(config_path, "r") as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            self.logger = logging.getLogger(self.__class__.__name__)
            self.logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return {}

    def _setup(self):
        """Initialize agent-specific settings. Override in subclasses."""
        pass

    @abstractmethod
    def run(self, task: str, **kwargs) -> Any:
        """
        Execute the agent's main task.

        Args:
            task: The task description or prompt.
            **kwargs: Additional arguments.

        Returns:
            The result of the task execution.
        """
        pass

    def add_to_memory(self, entry: Dict[str, Any]) -> None:
        """Add an entry to the agent's short-term memory."""
        self.memory.append(entry)
        self.logger.debug(f"Added to memory: {entry.get('role', 'unknown')}")

    def get_memory(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Retrieve memory entries, optionally limited."""
        if limit:
            return self.memory[-limit:]
        return self.memory

    def clear_memory(self) -> None:
        """Clear the agent's short-term memory."""
        self.memory.clear()
        self.logger.info("Memory cleared.")

    def register_tool(self, name: str, tool_fn: Any) -> None:
        """Register a tool function for the agent to use."""
        self.tools[name] = tool_fn
        self.logger.info(f"Tool registered: {name}")

    def execute_tool(self, name: str, **kwargs) -> Any:
        """Execute a registered tool by name."""
        if name not in self.tools:
            raise ValueError(f"Tool '{name}' not found. Available: {list(self.tools.keys())}")
        self.logger.info(f"Executing tool: {name}")
        return self.tools[name](**kwargs)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} tools={list(self.tools.keys())}>"
