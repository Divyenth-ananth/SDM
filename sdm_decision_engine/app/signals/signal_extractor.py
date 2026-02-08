from typing import Dict, List, Tuple, Optional
from ..schemas.input_schema import CaseInput
from datetime import datetime, timedelta


def _text_contains(text: str, keywords: List[str]) -> bool:
    t = (text or "").lower()
    return any(k.lower() in t for k in keywords)


def extract_signals(case: CaseInput) -> Tuple[Dict[str, float], List[str]]:
    """Extract interpretable signals from structured and unstructured inputs.

    Returns (signals, unknowns)
    - signals: mapping signal_name -> signal_strength (0..1)
    - unknowns: list of missing or ambiguous fields
    """

    structured = case.structured or {}
    signals = {}
    unknowns: List[str] = []

    # Structured signals
    if getattr(structured, "guardian_available", None) is True:
        signals["guardian_support_present"] = 1.0
    elif getattr(structured, "guardian_available", None) is False:
        signals["guardian_support_present"] = 0.0
    else:
        unknowns.append("guardian_available")

    if getattr(structured, "income_verified", None) is True:
        signals["stable_income_verified"] = 1.0
    elif getattr(structured, "income_verified", None) is False:
        signals["stable_income_verified"] = 0.0
    else:
        unknowns.append("income_verified")

    age = getattr(structured, "age", None)
    if age is None:
        unknowns.append("age")
    else:
        signals["age_over_65"] = 1.0 if age >= 65 else 0.0

    med_cond = getattr(structured, "medical_condition", None)
    if med_cond:
        m = med_cond.lower()
        if "dementia" in m or "alzheim" in m:
            signals["medical_risk_dementia"] = 1.0
        elif "autism" in m:
            signals["medical_autism_flag"] = 0.5
        else:
            signals["medical_other"] = 0.2
    else:
        unknowns.append("medical_condition")

    if getattr(structured, "medication_adherence_history", None) is None:
        unknowns.append("medication_adherence_history")
    else:
        adh = getattr(structured, "medication_adherence_history") or ""
        if "non" in adh.lower() or "poor" in adh.lower():
            signals["med_nonadherent"] = 1.0
        elif "good" in adh.lower() or "adherent" in adh.lower():
            signals["med_adherent"] = 1.0
        else:
            # ambiguous textual adherence
            signals["med_adherence_ambiguous"] = 0.5

    # Unstructured text parsing (very simple keyword rules)
    text = case.unstructured or ""
    if text:
        if _text_contains(text, ["stable family support", "family support", "family present"]):
            signals["family_support_mentioned"] = 1.0
        if _text_contains(text, ["confusion", "disoriented", "wandering"]):
            signals["behavioral_confusion_mentioned"] = 1.0
        if _text_contains(text, ["financially stable", "income stable"]):
            signals["text_income_stable"] = 0.8
    else:
        # no unstructured context is not an error, but note absence
        unknowns.append("unstructured_context")

    # Hedging/ambiguous language detection (low-cost check)
    hedges = ["sometimes", "possibly", "may", "might", "appears to", "appears", "seems to", "seems"]
    if _text_contains(text, hedges):
        signals["ambiguous_language"] = 0.4

    # Contradiction detection between structured and unstructured
    # Simple rules: guardian vs family mentions, income_verified vs income mentions
    guardian_text_negative = ["no guardian", "guardian not", "no family support", "family absent", "no family"]
    guardian_text_positive = ["guardian", "family support", "family present", "family helps"]
    g_struct = getattr(structured, "guardian_available", None)
    g_text_pos = _text_contains(text, guardian_text_positive)
    g_text_neg = _text_contains(text, guardian_text_negative)
    if g_struct is True and g_text_neg:
        signals["contradiction_guardian"] = 1.0
        unknowns.append("contradiction:guardian")
    if g_struct is False and g_text_pos:
        signals["contradiction_guardian"] = 1.0
        unknowns.append("contradiction:guardian")

    # Income contradiction
    income_text_pos = _text_contains(text, ["income stable", "financially stable", "income verified"]) 
    inc_struct = getattr(structured, "income_verified", None)
    if inc_struct is True and _text_contains(text, ["income unstable", "financially unstable", "no income"]):
        signals["contradiction_income"] = 1.0
        unknowns.append("contradiction:income")
    if inc_struct is False and income_text_pos:
        signals["contradiction_income"] = 1.0
        unknowns.append("contradiction:income")

    # Staleness detection: if structured.last_updated exists and is older than 1 year, mark unknown/stale
    try:
        last_updated = getattr(structured, "last_updated", None)
        if isinstance(last_updated, datetime):
            if last_updated < datetime.utcnow() - timedelta(days=365):
                signals["stale_structured_data"] = 1.0
                unknowns.append("stale_structured_data")
    except Exception:
        # ignore unexpected timestamp formats; keep deterministic
        pass

    return signals, unknowns
