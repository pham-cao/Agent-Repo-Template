# ============================================================
# Tests - Memory Tests
# ============================================================

import unittest
import os
import tempfile
from agents.base_agent import BaseAgent


class MemoryTestAgent(BaseAgent):
    """Agent for testing memory functionality."""

    def run(self, task: str, **kwargs):
        self.add_to_memory({"role": "user", "content": task})
        return {"task": task}


class TestMemory(unittest.TestCase):
    """Tests for agent memory management."""

    def setUp(self):
        self.agent = MemoryTestAgent.__new__(MemoryTestAgent)
        self.agent.config = {}
        self.agent.memory = []
        self.agent.tools = {}
        import logging

        self.agent.logger = logging.getLogger("MemoryTest")

    def test_add_memory_entry(self):
        self.agent.add_to_memory({"role": "user", "content": "Hello"})
        self.assertEqual(len(self.agent.memory), 1)
        self.assertEqual(self.agent.memory[0]["content"], "Hello")

    def test_memory_ordering(self):
        for i in range(3):
            self.agent.add_to_memory({"role": "user", "content": f"msg_{i}"})
        self.assertEqual(self.agent.memory[0]["content"], "msg_0")
        self.assertEqual(self.agent.memory[2]["content"], "msg_2")

    def test_memory_limit(self):
        for i in range(10):
            self.agent.add_to_memory({"role": "user", "content": f"msg_{i}"})
        recent = self.agent.get_memory(limit=3)
        self.assertEqual(len(recent), 3)
        self.assertEqual(recent[0]["content"], "msg_7")

    def test_clear_memory(self):
        self.agent.add_to_memory({"role": "user", "content": "test"})
        self.assertEqual(len(self.agent.memory), 1)
        self.agent.clear_memory()
        self.assertEqual(len(self.agent.memory), 0)

    def test_memory_types(self):
        entries = [
            {"role": "user", "content": "question"},
            {"role": "assistant", "content": "answer"},
            {"role": "system", "content": "instruction"},
        ]
        for entry in entries:
            self.agent.add_to_memory(entry)
        self.assertEqual(len(self.agent.memory), 3)

    def test_memory_with_metadata(self):
        self.agent.add_to_memory(
            {
                "role": "tool",
                "content": "result",
                "tool_name": "web_search",
                "timestamp": "2024-01-01",
            }
        )
        entry = self.agent.memory[0]
        self.assertEqual(entry["tool_name"], "web_search")


if __name__ == "__main__":
    unittest.main()
