from typing import Dict, List, Optional


def build_explanation(decision: str, confidence: float, signals: Dict[str, float],
                      top_signals: List[str], unknowns: List[str], escalation_reason: Optional[str]):
    """Build a human-readable, structured explanation for the decision."""
    # Prioritize unknowns by simple heuristic: known high-risk unknown keywords first
    priority_order = ["medical_condition", "medication_adherence_history", "guardian_available", "stale_structured_data"]
    prioritized_unknowns = sorted(unknowns, key=lambda x: (0 if x in priority_order else 1, x))

    contradictions = [u for u in unknowns if u.startswith("contradiction:")]

    explanation = {
        "decision": decision,
        "confidence_score": round(confidence, 3),
        "contributing_signals": top_signals,
        "all_signals": {k: float(v) for k, v in signals.items()},
        "unknowns": unknowns,
        "prioritized_unknowns": prioritized_unknowns,
        "contradictions": contradictions,
        "escalation_reason": escalation_reason,
    }
    return explanation
