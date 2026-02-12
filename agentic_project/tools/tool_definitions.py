# ============================================================
# Tool Definitions - Custom functions and API calls
# ============================================================

from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class ToolParameter:
    """Defines a single parameter for a tool."""

    name: str
    type: str  # "string", "integer", "float", "boolean", "list", "dict"
    description: str
    required: bool = True
    default: Any = None


@dataclass
class ToolDefinition:
    """
    Defines a tool that agents can use.
    Tools are functions with structured input/output definitions.
    """

    name: str
    description: str
    parameters: List[ToolParameter] = field(default_factory=list)
    function: Optional[Callable] = None
    category: str = "general"
    requires_auth: bool = False

    def validate_args(self, args: Dict[str, Any]) -> bool:
        """Validate that required arguments are provided."""
        required_params = {p.name for p in self.parameters if p.required}
        provided_params = set(args.keys())
        missing = required_params - provided_params
        if missing:
            raise ValueError(f"Missing required parameters: {missing}")
        return True

    def execute(self, **kwargs) -> Any:
        """Execute the tool function with given arguments."""
        if self.function is None:
            raise NotImplementedError(
                f"Tool '{self.name}' has no function implementation."
            )
        self.validate_args(kwargs)
        return self.function(**kwargs)

    def to_schema(self) -> Dict[str, Any]:
        """Convert tool definition to OpenAI-compatible function schema."""
        properties = {}
        required = []
        for param in self.parameters:
            properties[param.name] = {
                "type": param.type,
                "description": param.description,
            }
            if param.required:
                required.append(param.name)

        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }


class ToolRegistry:
    """Registry for managing available tools."""

    def __init__(self):
        self._tools: Dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        """Register a tool."""
        self._tools[tool.name] = tool

    def get(self, name: str) -> ToolDefinition:
        """Get a tool by name."""
        if name not in self._tools:
            raise KeyError(
                f"Tool '{name}' not registered. Available: {self.list_tools()}"
            )
        return self._tools[name]

    def list_tools(self) -> List[str]:
        """List all registered tool names."""
        return list(self._tools.keys())

    def get_schemas(self) -> List[Dict[str, Any]]:
        """Get all tool schemas for LLM function calling."""
        return [tool.to_schema() for tool in self._tools.values()]

    def execute(self, name: str, **kwargs) -> Any:
        """Execute a tool by name."""
        return self.get(name).execute(**kwargs)


# --- Built-in Tool Definitions ---


def _web_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Placeholder web search implementation."""
    return [{"title": f"Result for: {query}", "source": "web", "snippet": "..."}]


def _read_document(path: str) -> str:
    """Read a document from a file path."""
    with open(path, "r") as f:
        return f.read()


WEB_SEARCH_TOOL = ToolDefinition(
    name="web_search",
    description="Search the web for information",
    parameters=[
        ToolParameter("query", "string", "The search query"),
        ToolParameter(
            "max_results",
            "integer",
            "Maximum results to return",
            required=False,
            default=5,
        ),
    ],
    function=_web_search,
    category="search",
)

DOCUMENT_READER_TOOL = ToolDefinition(
    name="document_reader",
    description="Read and parse documents from files",
    parameters=[
        ToolParameter("path", "string", "Path to the document file"),
    ],
    function=_read_document,
    category="io",
)

# Global registry
tool_registry = ToolRegistry()
tool_registry.register(WEB_SEARCH_TOOL)
tool_registry.register(DOCUMENT_READER_TOOL)
