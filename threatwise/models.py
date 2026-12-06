"""Data models for safe, explainable risk assessments."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum


class RiskLevel(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


@dataclass(frozen=True)
class Finding:
    label: str
    explanation: str
    weight: int


@dataclass
class Assessment:
    risk: RiskLevel
    score: int
    category: str
    findings: list[Finding]
    next_steps: list[str]
    confidence: str
    ai_context: str | None = None
    limitations: str = (
        "This is an automated safety assessment, not verified threat intelligence "
        "or proof that a sender, organisation, or link is malicious."
    )

    @property
    def source(self) -> str:
        return "rules + optional AI context" if self.ai_context else "explainable rules"

    def evidence_labels(self) -> list[str]:
        return [finding.label for finding in self.findings]
