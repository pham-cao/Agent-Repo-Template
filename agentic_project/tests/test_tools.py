# ============================================================
# Tests - Tool Tests
# ============================================================

import unittest
from tools.tool_definitions import (
    ToolDefinition,
    ToolParameter,
    ToolRegistry,
    tool_registry,
    WEB_SEARCH_TOOL,
    DOCUMENT_READER_TOOL,
)


class TestToolDefinition(unittest.TestCase):
    """Tests for ToolDefinition."""

    def test_tool_creation(self):
        tool = ToolDefinition(
            name="test_tool",
            description="A test tool",
            parameters=[ToolParameter("input", "string", "Test input")],
            function=lambda input="": input.upper(),
        )
        self.assertEqual(tool.name, "test_tool")

    def test_tool_execute(self):
        tool = ToolDefinition(
            name="echo",
            description="Echo input",
            parameters=[ToolParameter("msg", "string", "Message")],
            function=lambda msg="": msg,
        )
        result = tool.execute(msg="hello")
        self.assertEqual(result, "hello")

    def test_validate_args_missing(self):
        tool = ToolDefinition(
            name="test",
            description="Test",
            parameters=[ToolParameter("required_arg", "string", "Required")],
        )
        with self.assertRaises(ValueError):
            tool.validate_args({})

    def test_validate_args_valid(self):
        tool = ToolDefinition(
            name="test",
            description="Test",
            parameters=[ToolParameter("arg", "string", "Arg")],
        )
        self.assertTrue(tool.validate_args({"arg": "value"}))

    def test_to_schema(self):
        tool = ToolDefinition(
            name="my_tool",
            description="My tool",
            parameters=[
                ToolParameter("query", "string", "Search query"),
                ToolParameter("limit", "integer", "Max results", required=False),
            ],
        )
        schema = tool.to_schema()
        self.assertEqual(schema["function"]["name"], "my_tool")
        self.assertIn("query", schema["function"]["parameters"]["required"])
        self.assertNotIn("limit", schema["function"]["parameters"]["required"])


class TestToolRegistry(unittest.TestCase):
    """Tests for ToolRegistry."""

    def setUp(self):
        self.registry = ToolRegistry()

    def test_register_and_get(self):
        tool = ToolDefinition(name="test", description="Test")
        self.registry.register(tool)
        self.assertEqual(self.registry.get("test").name, "test")

    def test_get_missing_tool(self):
        with self.assertRaises(KeyError):
            self.registry.get("nonexistent")

    def test_list_tools(self):
        self.registry.register(ToolDefinition(name="a", description="A"))
        self.registry.register(ToolDefinition(name="b", description="B"))
        self.assertEqual(sorted(self.registry.list_tools()), ["a", "b"])

    def test_global_registry(self):
        self.assertIn("web_search", tool_registry.list_tools())
        self.assertIn("document_reader", tool_registry.list_tools())


if __name__ == "__main__":
    unittest.main()
