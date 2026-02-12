# ============================================================
# Roles - Agent role definitions and permissions
# ============================================================

from dataclasses import dataclass, field
from typing import List, Dict, Any
from enum import Enum


class Permission(Enum):
    """Available agent permissions."""

    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    SEARCH = "search"
    MEMORY_ACCESS = "memory_access"
    TOOL_USE = "tool_use"
    ADMIN = "admin"


@dataclass
class Role:
    """
    Defines an agent role with specific permissions and capabilities.
    """

    name: str
    description: str
    permissions: List[Permission] = field(default_factory=list)
    allowed_tools: List[str] = field(default_factory=list)
    max_tokens: int = 4096
    priority: int = 1  # Higher = more priority

    def has_permission(self, permission: Permission) -> bool:
        """Check if role has a specific permission."""
        return Permission.ADMIN in self.permissions or permission in self.permissions

    def can_use_tool(self, tool_name: str) -> bool:
        """Check if role is allowed to use a specific tool."""
        return "*" in self.allowed_tools or tool_name in self.allowed_tools

    def to_dict(self) -> Dict[str, Any]:
        """Serialize role to dictionary."""
        return {
            "name": self.name,
            "description": self.description,
            "permissions": [p.value for p in self.permissions],
            "allowed_tools": self.allowed_tools,
            "max_tokens": self.max_tokens,
            "priority": self.priority,
        }


# --- Predefined Roles ---

RESEARCHER_ROLE = Role(
    name="researcher",
    description="Research and information gathering specialist",
    permissions=[
        Permission.READ,
        Permission.SEARCH,
        Permission.MEMORY_ACCESS,
        Permission.TOOL_USE,
    ],
    allowed_tools=["web_search", "document_reader", "summarizer"],
    max_tokens=8192,
    priority=2,
)

CODER_ROLE = Role(
    name="coder",
    description="Code generation and review specialist",
    permissions=[
        Permission.READ,
        Permission.WRITE,
        Permission.EXECUTE,
        Permission.TOOL_USE,
    ],
    allowed_tools=["code_executor", "linter", "file_writer"],
    max_tokens=8192,
    priority=2,
)

ORCHESTRATOR_ROLE = Role(
    name="orchestrator",
    description="Task planning and agent coordination",
    permissions=[Permission.ADMIN],
    allowed_tools=["*"],
    max_tokens=4096,
    priority=3,
)

ASSISTANT_ROLE = Role(
    name="assistant",
    description="General-purpose assistant with limited permissions",
    permissions=[Permission.READ, Permission.SEARCH, Permission.TOOL_USE],
    allowed_tools=["web_search", "summarizer"],
    max_tokens=4096,
    priority=1,
)

# Role registry
ROLE_REGISTRY: Dict[str, Role] = {
    "researcher": RESEARCHER_ROLE,
    "coder": CODER_ROLE,
    "orchestrator": ORCHESTRATOR_ROLE,
    "assistant": ASSISTANT_ROLE,
}


def get_role(name: str) -> Role:
    """Get a role by name from the registry."""
    if name not in ROLE_REGISTRY:
        raise ValueError(
            f"Role '{name}' not found. Available: {list(ROLE_REGISTRY.keys())}"
        )
    return ROLE_REGISTRY[name]


def register_role(role: Role) -> None:
    """Register a custom role."""
    ROLE_REGISTRY[role.name] = role
