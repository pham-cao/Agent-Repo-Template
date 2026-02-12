# ============================================================
# Tests - Workflow Tests
# ============================================================

import unittest
from workflows.task_planning import TaskPlanner, TaskStep, TaskStatus


class TestTaskPlanner(unittest.TestCase):
    """Tests for the TaskPlanner class."""

    def setUp(self):
        self.planner = TaskPlanner()

    def test_create_plan(self):
        subtasks = [
            {"description": "Research topic", "agent_type": "research"},
            {"description": "Write code", "agent_type": "code", "dependencies": [0]},
            {"description": "Review output", "agent_type": "base", "dependencies": [1]},
        ]
        plan = self.planner.create_plan("Build feature", subtasks)
        self.assertEqual(len(plan), 3)
        self.assertEqual(plan[0].description, "Research topic")

    def test_get_next_steps(self):
        subtasks = [
            {"description": "Step 1", "agent_type": "base"},
            {"description": "Step 2", "agent_type": "base", "dependencies": [0]},
        ]
        self.planner.create_plan("Test", subtasks)
        next_steps = self.planner.get_next_steps()
        self.assertEqual(len(next_steps), 1)
        self.assertEqual(next_steps[0].description, "Step 1")

    def test_mark_completed(self):
        subtasks = [
            {"description": "Step 1", "agent_type": "base"},
            {"description": "Step 2", "agent_type": "base", "dependencies": [0]},
        ]
        self.planner.create_plan("Test", subtasks)
        self.planner.mark_completed(0, result="done")

        next_steps = self.planner.get_next_steps()
        self.assertEqual(len(next_steps), 1)
        self.assertEqual(next_steps[0].description, "Step 2")

    def test_is_complete(self):
        subtasks = [{"description": "Only step", "agent_type": "base"}]
        self.planner.create_plan("Test", subtasks)
        self.assertFalse(self.planner.is_complete())
        self.planner.mark_completed(0)
        self.assertTrue(self.planner.is_complete())

    def test_mark_failed(self):
        subtasks = [{"description": "Failing step", "agent_type": "base"}]
        self.planner.create_plan("Test", subtasks)
        self.planner.mark_failed(0, error="Something went wrong")
        self.assertTrue(self.planner.has_failures())

    def test_plan_summary(self):
        subtasks = [
            {"description": "Step 1", "agent_type": "base"},
            {"description": "Step 2", "agent_type": "code"},
        ]
        self.planner.create_plan("Test", subtasks)
        summary = self.planner.get_plan_summary()
        self.assertEqual(summary["total_steps"], 2)

    def test_parallel_steps(self):
        subtasks = [
            {"description": "Parallel A", "agent_type": "research"},
            {"description": "Parallel B", "agent_type": "code"},
            {"description": "Final", "agent_type": "base", "dependencies": [0, 1]},
        ]
        self.planner.create_plan("Test", subtasks)
        next_steps = self.planner.get_next_steps()
        self.assertEqual(len(next_steps), 2)  # Both parallel steps ready


class TestTaskStep(unittest.TestCase):
    """Tests for TaskStep."""

    def test_is_ready_no_deps(self):
        step = TaskStep(id=0, description="No deps", agent_type="base")
        self.assertTrue(step.is_ready(set()))

    def test_is_ready_with_deps(self):
        step = TaskStep(
            id=1, description="Has deps", agent_type="base", dependencies=[0]
        )
        self.assertFalse(step.is_ready(set()))
        self.assertTrue(step.is_ready({0}))

    def test_to_dict(self):
        step = TaskStep(id=0, description="Test", agent_type="base")
        d = step.to_dict()
        self.assertEqual(d["id"], 0)
        self.assertEqual(d["status"], "pending")


if __name__ == "__main__":
    unittest.main()
