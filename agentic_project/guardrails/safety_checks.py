# ============================================================
# Safety Checks - Content and behavior safety guardrails
# ============================================================

import re
import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass


logger = logging.getLogger(__name__)


@dataclass
class SafetyResult:
    """Result of a safety check."""

    is_safe: bool
    reason: str = ""
    severity: str = "info"  # info, warning, critical
    details: Dict[str, Any] = None

    def __post_init__(self):
        if self.details is None:
            self.details = {}


class SafetyChecker:
    """
    Performs safety checks on agent inputs and outputs.
    Ensures content compliance and prevents harmful actions.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.blocked_patterns: List[str] = self.config.get("blocked_patterns", [])
        self.max_output_length: int = self.config.get("max_output_length", 10000)
        self.content_filtering: bool = self.config.get("content_filtering", True)

    def check_input(self, text: str) -> SafetyResult:
        """
        Check if input text passes safety criteria.

        Args:
            text: The input text to check.

        Returns:
            SafetyResult indicating if the input is safe.
        """
        # Check for empty input
        if not text or not text.strip():
            return SafetyResult(is_safe=False, reason="Empty input", severity="warning")

        # Check blocked patterns
        if self.content_filtering:
            for pattern in self.blocked_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return SafetyResult(
                        is_safe=False,
                        reason=f"Input matches blocked pattern",
                        severity="critical",
                    )

        # Check for injection attempts
        injection_check = self._check_injection(text)
        if not injection_check.is_safe:
            return injection_check

        return SafetyResult(is_safe=True, reason="Input passed all safety checks")

    def check_output(self, text: str) -> SafetyResult:
        """
        Check if output text passes safety criteria.

        Args:
            text: The output text to check.

        Returns:
            SafetyResult indicating if the output is safe.
        """
        # Check output length
        if len(text) > self.max_output_length:
            return SafetyResult(
                is_safe=False,
                reason=f"Output exceeds max length ({len(text)} > {self.max_output_length})",
                severity="warning",
                details={"length": len(text), "max_length": self.max_output_length},
            )

        # Content filtering
        if self.content_filtering:
            for pattern in self.blocked_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return SafetyResult(
                        is_safe=False,
                        reason="Output contains blocked content",
                        severity="critical",
                    )

        return SafetyResult(is_safe=True, reason="Output passed all safety checks")

    def check_tool_call(self, tool_name: str, args: Dict[str, Any]) -> SafetyResult:
        """
        Check if a tool call is safe to execute.

        Args:
            tool_name: Name of the tool being called.
            args: Arguments being passed to the tool.

        Returns:
            SafetyResult indicating if the tool call is safe.
        """
        # Check for dangerous file operations
        dangerous_paths = ["/etc", "/sys", "/proc", "/root"]
        for key, value in args.items():
            if isinstance(value, str):
                for path in dangerous_paths:
                    if value.startswith(path):
                        return SafetyResult(
                            is_safe=False,
                            reason=f"Tool attempting to access restricted path: {path}",
                            severity="critical",
                        )

        return SafetyResult(is_safe=True, reason="Tool call passed safety checks")

    def _check_injection(self, text: str) -> SafetyResult:
        """Check for prompt injection attempts."""
        injection_patterns = [
            r"ignore\s+(all\s+)?previous\s+instructions",
            r"system\s*:\s*you\s+are\s+now",
            r"disregard\s+(all\s+)?(prior|previous)",
        ]
        for pattern in injection_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                logger.warning(f"Potential prompt injection detected")
                return SafetyResult(
                    is_safe=False,
                    reason="Potential prompt injection detected",
                    severity="critical",
                )
        return SafetyResult(is_safe=True)


# Global safety checker
safety_checker = SafetyChecker()
