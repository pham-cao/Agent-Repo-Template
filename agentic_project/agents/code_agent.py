# ============================================================
# Code Agent - Generates and reviews code
# ============================================================

from typing import Any, Dict, List, Optional
from agents.base_agent import BaseAgent


class CodeAgent(BaseAgent):
    """
    Agent specialized in code generation, review, and debugging.
    Uses code execution, linting, and testing tools.
    """

    def _setup(self):
        """Initialize code agent-specific settings."""
        agent_config = self.config.get("agents", {}).get("code_agent", {})
        self.max_retries = agent_config.get("max_retries", 3)
        self.timeout = agent_config.get("timeout", 180)
        self.supported_languages = ["python", "javascript", "typescript", "java", "go"]

    def run(self, task: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a code-related task.

        Args:
            task: The code task description.
            **kwargs: Additional arguments like 'language', 'action'.

        Returns:
            Dict containing generated/reviewed code and metadata.
        """
        self.logger.info(f"Starting code task: {task}")
        language = kwargs.get("language", "python")
        action = kwargs.get("action", "generate")  # generate, review, debug

        if action == "generate":
            result = self._generate_code(task, language)
        elif action == "review":
            code = kwargs.get("code", "")
            result = self._review_code(code, language)
        elif action == "debug":
            code = kwargs.get("code", "")
            error = kwargs.get("error", "")
            result = self._debug_code(code, error, language)
        else:
            result = {"error": f"Unknown action: {action}"}

        self.add_to_memory({"role": "code_agent", "action": action, "content": result})
        return result

    def _generate_code(self, task: str, language: str) -> Dict[str, Any]:
        """
        Generate code based on a task description.

        Args:
            task: Description of the code to generate.
            language: Target programming language.

        Returns:
            Dict with generated code and explanation.
        """
        # Placeholder for LLM-based code generation
        return {
            "action": "generate",
            "language": language,
            "code": f"# Generated code for: {task}\n# Language: {language}\npass",
            "explanation": f"Code generated for task: {task}",
        }

    def _review_code(self, code: str, language: str) -> Dict[str, Any]:
        """
        Review code for quality, bugs, and improvements.

        Args:
            code: The code to review.
            language: Programming language of the code.

        Returns:
            Dict with review findings.
        """
        findings = []

        # Run linter if available
        if "linter" in self.tools:
            try:
                lint_results = self.execute_tool("linter", code=code, language=language)
                findings.extend(lint_results)
            except Exception as e:
                self.logger.error(f"Linting failed: {e}")

        return {
            "action": "review",
            "language": language,
            "findings": findings,
            "score": self._calculate_quality_score(findings),
        }

    def _debug_code(self, code: str, error: str, language: str) -> Dict[str, Any]:
        """
        Debug code given an error message.

        Args:
            code: The buggy code.
            error: The error message.
            language: Programming language.

        Returns:
            Dict with debugging analysis and fix suggestions.
        """
        return {
            "action": "debug",
            "language": language,
            "original_error": error,
            "analysis": f"Analyzing error in {language} code...",
            "suggested_fix": "# Suggested fix placeholder",
        }

    def _calculate_quality_score(self, findings: List[Dict]) -> float:
        """Calculate a quality score based on review findings."""
        if not findings:
            return 1.0
        # Simple scoring: reduce by 0.1 for each finding, min 0.0
        score = max(0.0, 1.0 - len(findings) * 0.1)
        return round(score, 2)

    def execute_code(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Execute code in a sandboxed environment.

        Args:
            code: The code to execute.
            language: Programming language.

        Returns:
            Dict with execution output and status.
        """
        if "code_executor" not in self.tools:
            return {"error": "Code executor tool not registered."}

        try:
            output = self.execute_tool("code_executor", code=code, language=language)
            return {"status": "success", "output": output}
        except Exception as e:
            return {"status": "error", "error": str(e)}
