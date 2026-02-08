# SDM Decision Engine (MVP)

Minimal backend MVP for a supported decision-making evaluation pipeline.

Structure

sdm_decision_engine/
├── app/ (implementation)
├── tests/ (pytest-based tests)
├── requirements.txt
└── README.md

Quick start (virtualenv):

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API

POST /evaluate

Payload example:

```json
{
  "input_data": {
    "structured": {
      "age": 68,
      "income_verified": true,
      "guardian_available": true,
      "medical_condition": "early dementia"
    },
    "unstructured": "Patient has occasional confusion but stable family support."
  }
}
```

Note: The MVP focuses on backend architecture, deterministic rules, and explainability.

Recent updates (MVP extensions):
- Contradiction detection between structured and unstructured inputs (flags in `unknowns`).
- Hedging/ambiguous language detection reduces signal strength.
- `StructuredInput.last_updated` timestamp supported; stale data is flagged and penalized.
- Unknowns are prioritized in explanations; prioritized_unknowns and contradictions are included in responses.

Operational notes:
- Thresholds and policy should be treated as configurable operational parameters (`app/config/thresholds.py`).
- This MVP is deterministic and rule-based; treat recommendations as operator aids, not final decisions.
