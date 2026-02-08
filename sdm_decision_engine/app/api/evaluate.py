from fastapi import APIRouter
from ..schemas.input_schema import CaseInput
from ..schemas.output_schema import EvaluationOutput
from ..signals.signal_extractor import extract_signals
from ..scoring.scorer import score_signals
from ..policy.decision_policy import decide
from ..explainability.explanation_builder import build_explanation

router = APIRouter()


@router.post("/evaluate", response_model=EvaluationOutput)
def evaluate(case_input: CaseInput):
    # 1. Extract signals and unknowns
    signals, unknowns = extract_signals(case_input)

    # 2. Score: get normalized score and separate confidence
    score, confidence, top_signals = score_signals(signals, unknowns)

    # 3. Decision
    decision, escalation_reason = decide(score=score, confidence=confidence, unknowns=unknowns)

    # 4. Explanation (kept in payload for transparency)
    explanation = build_explanation(decision, confidence, signals, top_signals, unknowns, escalation_reason)

    output = {
        "decision": decision,
        "confidence_score": round(confidence, 3),
        "contributing_signals": top_signals,
        "unknowns": unknowns,
        "escalation_reason": escalation_reason,
    }

    return output
