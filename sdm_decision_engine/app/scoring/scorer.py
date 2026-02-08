from typing import Dict, List, Tuple


DEFAULT_WEIGHTS = {
    "guardian_support_present": 1.5,
    "stable_income_verified": 1.2,
    "age_over_65": 0.5,
    "medical_risk_dementia": -1.0,
    "medical_autism_flag": 0.2,
    "medical_other": 0.1,
    "med_nonadherent": -1.0,
    "med_adherent": 0.8,
    "med_adherence_ambiguous": -0.2,
    "family_support_mentioned": 0.9,
    "behavioral_confusion_mentioned": -0.9,
    "text_income_stable": 0.6,
}

# Unknown importance weights: some unknowns are riskier and penalize confidence more
UNKNOWN_WEIGHTS = {
    "medication_adherence_history": 0.4,
    "medical_condition": 0.4,
    "guardian_available": 0.3,
    "income_verified": 0.2,
    "unstructured_context": 0.1,
    "stale_structured_data": 0.5,
}


def score_signals(signals: Dict[str, float], unknowns: List[str],
                  weights: Dict[str, float] = None) -> Tuple[float, float, List[str]]:
    """Compute normalized score (0..1), confidence (0..1), and top contributing signals.

    - score: normalized aggregated signal strength (0..1)
    - confidence: score adjusted by unknowns penalty (0..1)
    """

    if weights is None:
        weights = DEFAULT_WEIGHTS

    # Calculate raw positive and negative contributions
    pos_total = sum(w for k, w in weights.items() if w > 0)
    raw = 0.0
    contributions: List[tuple] = []
    for k, v in signals.items():
        w = weights.get(k, 0.0)
        contrib = w * float(v)
        raw += contrib
        contributions.append((k, contrib))

    # Normalize raw into 0..1 using theoretical min/max
    neg_total = -sum(w for k, w in weights.items() if w < 0)
    max_possible = pos_total
    min_possible = -neg_total

    if max_possible + min_possible == 0:
        normalized = 0.0
    else:
        shifted = raw + min_possible
        span = max_possible + min_possible
        normalized = max(0.0, min(1.0, shifted / span))

    # Confidence considers unknowns: weight unknowns by importance and compute penalty
    total_unknown_weight = 0.0
    for u in unknowns:
        total_unknown_weight += UNKNOWN_WEIGHTS.get(u, 0.1)

    # Normalize unknown penalty into 0..1 range (cap at 0.9 to avoid zeroing out)
    unknown_penalty = min(0.9, total_unknown_weight)
    confidence = max(0.0, normalized * max(0.0, (1 - unknown_penalty)))

    # Determine top contributing signals (by absolute contribution)
    contributions.sort(key=lambda x: -abs(x[1]))
    top_signals = [k for k, _ in contributions if abs(_) > 0][:5]

    return normalized, confidence, top_signals
