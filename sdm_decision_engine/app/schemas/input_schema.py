from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class StructuredInput(BaseModel):
    age: Optional[int] = None
    income_verified: Optional[bool] = None
    guardian_available: Optional[bool] = None
    medical_condition: Optional[str] = None
    medication_adherence_history: Optional[str] = None
    # When the structured data was last updated. Used to detect stale data.
    last_updated: Optional[datetime] = None


class CaseInput(BaseModel):
    structured: Optional[StructuredInput] = StructuredInput()
    unstructured: Optional[str] = None
