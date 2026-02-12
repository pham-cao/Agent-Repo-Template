# ============================================================
# Ethics Policy - Ethical behavior and compliance checks
# ============================================================

import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum


logger = logging.getLogger(__name__)


class EthicsCategory(Enum):
    """Categories of ethical considerations."""

    BIAS = "bias"
    FAIRNESS = "fairness"
    PRIVACY = "privacy"
    TRANSPARENCY = "transparency"
    SAFETY = "safety"
    ACCOUNTABILITY = "accountability"


@dataclass
class EthicsViolation:
    """Represents an ethics policy violation."""

    category: EthicsCategory
    description: str
    severity: str  # low, medium, high, critical
    recommendation: str = ""


@dataclass
class EthicsReport:
    """Report from an ethics review."""

    is_compliant: bool
    violations: List[EthicsViolation] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    reviewed_content: str = ""

    def add_violation(self, violation: EthicsViolation) -> None:
        """Add a violation to the report."""
        self.violations.append(violation)
        self.is_compliant = False

    def summary(self) -> Dict[str, Any]:
        """Generate a summary of the ethics report."""
        return {
            "is_compliant": self.is_compliant,
            "total_violations": len(self.violations),
            "violations_by_category": self._count_by_category(),
            "recommendations": self.recommendations,
        }

    def _count_by_category(self) -> Dict[str, int]:
        counts = {}
        for v in self.violations:
            cat = v.category.value
            counts[cat] = counts.get(cat, 0) + 1
        return counts


class EthicsPolicy:
    """
    Enforces ethical policies for agent behavior.
    Checks for bias, fairness, privacy, and transparency compliance.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.bias_detection = self.config.get("bias_detection", True)
        self.fairness_check = self.config.get("fairness_check", True)
        self.transparency_logging = self.config.get("transparency_logging", True)
        self.audit_log: List[Dict[str, Any]] = []

    def review(self, content: str, context: Optional[Dict] = None) -> EthicsReport:
        """
        Perform an ethics review on content.

        Args:
            content: The content to review.
            context: Optional context information.

        Returns:
            EthicsReport with findings.
        """
        report = EthicsReport(is_compliant=True, reviewed_content=content[:200])

        if self.bias_detection:
            self._check_bias(content, report)

        if self.fairness_check:
            self._check_fairness(content, report)

        self._check_privacy(content, report)
        self._check_transparency(context or {}, report)

        # Log the review
        if self.transparency_logging:
            self._log_review(report)

        return report

    def _check_bias(self, content: str, report: EthicsReport) -> None:
        """Check for potential bias in content."""
        # Placeholder for bias detection logic
        # In production, this would use NLP models or pattern matching
        logger.debug("Performing bias check...")

    def _check_fairness(self, content: str, report: EthicsReport) -> None:
        """Check for fairness in content and decisions."""
        logger.debug("Performing fairness check...")

    def _check_privacy(self, content: str, report: EthicsReport) -> None:
        """Check for privacy-sensitive information."""
        import re

        # Check for common PII patterns
        pii_patterns = {
            "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
            "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
            "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        }

        for pii_type, pattern in pii_patterns.items():
            if re.search(pattern, content):
                report.add_violation(
                    EthicsViolation(
                        category=EthicsCategory.PRIVACY,
                        description=f"Potential {pii_type} detected in content",
                        severity="high",
                        recommendation=f"Consider redacting {pii_type} information",
                    )
                )

    def _check_transparency(self, context: Dict, report: EthicsReport) -> None:
        """Check transparency requirements."""
        if not context.get("source_attribution", True):
            report.recommendations.append(
                "Consider adding source attribution for transparency"
            )

    def _log_review(self, report: EthicsReport) -> None:
        """Log the ethics review for audit purposes."""
        self.audit_log.append(report.summary())
        logger.info(
            f"Ethics review: compliant={report.is_compliant}, "
            f"violations={len(report.violations)}"
        )

    def get_audit_log(self) -> List[Dict[str, Any]]:
        """Get the audit log of all ethics reviews."""
        return self.audit_log


# Global ethics policy
ethics_policy = EthicsPolicy()
