"""
Threshold configuration for the decision policy.

Assumptions are documented here so thresholds are not unexplained magic numbers.

 - APPROVAL_THRESHOLD: score >= this value is considered for approval
 - REJECTION_THRESHOLD: score <= this value is considered for rejection
 - ESCALATION_CONFIDENCE: minimum confidence to avoid escalation

These values are intentionally simple defaults for an MVP and should be
configurable in production (env/config service) rather than hardcoded.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Thresholds:
    APPROVAL_THRESHOLD: float = 0.7
    REJECTION_THRESHOLD: float = 0.3
    ESCALATION_CONFIDENCE: float = 0.6


DEFAULT_THRESHOLDS = Thresholds()
