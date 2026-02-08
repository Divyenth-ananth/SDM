from typing import List, Optional
from pydantic import BaseModel


class EvaluationOutput(BaseModel):
    decision: str
    confidence_score: float
    contributing_signals: List[str]
    unknowns: List[str]
    escalation_reason: Optional[str] = None
