from typing import Dict, List, Optional, Tuple
from ..config.thresholds import DEFAULT_THRESHOLDS


def decide(score: float, confidence: float, unknowns: List[str],
           thresholds=DEFAULT_THRESHOLDS) -> Tuple[str, Optional[str]]:
    """Map score and confidence to a decision and optional escalation_reason.

    Policy (MVP):
      - If score >= APPROVAL_THRESHOLD and confidence >= ESCALATION_CONFIDENCE -> approve
      - If score <= REJECTION_THRESHOLD -> reject
      - Otherwise -> escalate (or escalate if confidence below ESCALATION_CONFIDENCE)
    """

    # Escalate immediately when confidence is below the escalation threshold
    if confidence < thresholds.ESCALATION_CONFIDENCE:
        reasons = [f"low_confidence:{confidence:.2f}"]
        if unknowns:
            reasons.append(f"missing_fields:{','.join(sorted(unknowns))}")
        return "escalate", ",".join(reasons)

    # If confidence is acceptable, map score to approve/reject/esc
    if score >= thresholds.APPROVAL_THRESHOLD:
        return "approve", None

    if score <= thresholds.REJECTION_THRESHOLD:
        return "reject", None

    return "escalate", "uncertain_score"
