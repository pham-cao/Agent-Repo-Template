# ============================================================
# Tests - Agent Tests
# ============================================================

import unittest
from unittest.mock import patch, MagicMock
from agents.base_agent import BaseAgent
from agents.research_agent import ResearchAgent
from agents.code_agent import CodeAgent
from agents.roles import Role, Permission, get_role, ROLE_REGISTRY


class ConcreteAgent(BaseAgent):
    """Concrete implementation for testing BaseAgent."""

    def run(self, task: str, **kwargs):
        return {"task": task, "status": "completed"}


class TestBaseAgent(unittest.TestCase):
    """Tests for the BaseAgent class."""

    def setUp(self):
        self.agent = ConcreteAgent.__new__(ConcreteAgent)
        self.agent.config = {}
        self.agent.memory = []
        self.agent.tools = {}
        import logging

        self.agent.logger = logging.getLogger("TestAgent")

    def test_add_to_memory(self):
        self.agent.add_to_memory({"role": "user", "content": "test"})
        self.assertEqual(len(self.agent.memory), 1)

    def test_get_memory(self):
        for i in range(5):
            self.agent.add_to_memory({"role": "user", "content": f"msg_{i}"})
        self.assertEqual(len(self.agent.get_memory()), 5)
        self.assertEqual(len(self.agent.get_memory(limit=2)), 2)

    def test_clear_memory(self):
        self.agent.add_to_memory({"role": "test", "content": "data"})
        self.agent.clear_memory()
        self.assertEqual(len(self.agent.memory), 0)

    def test_register_tool(self):
        def dummy_tool(**kwargs):
            return "result"

        self.agent.register_tool("dummy", dummy_tool)
        self.assertIn("dummy", self.agent.tools)

    def test_execute_tool(self):
        self.agent.register_tool("echo", lambda msg="": msg)
        result = self.agent.execute_tool("echo", msg="hello")
        self.assertEqual(result, "hello")

    def test_execute_unknown_tool(self):
        with self.assertRaises(ValueError):
            self.agent.execute_tool("nonexistent")

    def test_run(self):
        result = self.agent.run("test task")
        self.assertEqual(result["status"], "completed")


class TestRoles(unittest.TestCase):
    """Tests for the Roles module."""

    def test_role_has_permission(self):
        role = get_role("researcher")
        self.assertTrue(role.has_permission(Permission.READ))
        self.assertFalse(role.has_permission(Permission.ADMIN))

    def test_admin_has_all_permissions(self):
        role = get_role("orchestrator")
        self.assertTrue(role.has_permission(Permission.READ))
        self.assertTrue(role.has_permission(Permission.EXECUTE))

    def test_can_use_tool(self):
        role = get_role("coder")
        self.assertTrue(role.can_use_tool("code_executor"))
        self.assertFalse(role.can_use_tool("web_search"))

    def test_admin_can_use_any_tool(self):
        role = get_role("orchestrator")
        self.assertTrue(role.can_use_tool("anything"))

    def test_role_to_dict(self):
        role = get_role("assistant")
        d = role.to_dict()
        self.assertEqual(d["name"], "assistant")
        self.assertIn("read", d["permissions"])


if __name__ == "__main__":
    unittest.main()
