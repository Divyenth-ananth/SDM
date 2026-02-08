"""Manual testing script for SDM Decision Engine (MVP).

Usage:
  # Run the API server in another shell:
  uvicorn app.main:app --reload --app-dir sdm_decision_engine

  # Then run HTTP-mode tests:
  python scripts/manual_test.py --mode http

  # Or run the pipeline directly (no server required):
  python scripts/manual_test.py --mode direct

The script sends example payloads and prints the responses.
"""

import argparse
import json
from pathlib import Path


EXAMPLES = [
    {
        "label": "complete_supportive_case",
        "payload": {
            "structured": {
                "age": 68,
                "income_verified": True,
                "guardian_available": True,
                "medical_condition": "early dementia",
            },
            "unstructured": "Patient has occasional confusion but stable family support.",
        },
    },
    {
        "label": "unknowns_case",
        "payload": {"structured": {}, "unstructured": ""},
    },
    {
        "label": "conflict_case",
        "payload": {
            "structured": {
                "age": 30,
                "income_verified": False,
                "guardian_available": False,
                "medical_condition": "autism",
                "medication_adherence_history": "poor",
            },
            "unstructured": "Patient is independent but reports financial instability.",
        },
    },
]


def run_http_mode(base_url: str = "http://127.0.0.1:8000"):
    import httpx

    url = f"{base_url}/evaluate"
    print(f"Sending requests to {url}\n")
    for ex in EXAMPLES:
        print(f"=== {ex['label']} ===")
        r = httpx.post(url, json=ex["payload"], timeout=10.0)
        try:
            print(json.dumps(r.json(), indent=2))
        except Exception:
            print("Non-JSON response:", r.text)
        print()


def run_direct_mode():
    # Import pipeline components directly and run the same payloads
    from app.schemas.input_schema import CaseInput
    from app.signals.signal_extractor import extract_signals
    from app.scoring.scorer import score_signals
    from app.policy.decision_policy import decide
    from app.explainability.explanation_builder import build_explanation

    for ex in EXAMPLES:
        print(f"=== {ex['label']} ===")
        case = CaseInput(**ex["payload"])
        signals, unknowns = extract_signals(case)
        score, confidence, top = score_signals(signals, unknowns)
        decision, esc = decide(score=score, confidence=confidence, unknowns=unknowns)
        explanation = build_explanation(decision, confidence, signals, top, unknowns, esc)
        print(json.dumps(explanation, indent=2))
        print()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=("http", "direct"), default="direct")
    p.add_argument("--base-url", default="http://127.0.0.1:8000", help="API base URL for http mode")
    args = p.parse_args()

    # Ensure script is run from repo root or adjust working directory
    root = Path(__file__).resolve().parents[1]
    if str(root) not in __import__("sys").path:
        __import__("sys").path.insert(0, str(root))

    if args.mode == "http":
        run_http_mode(args.base_url)
    else:
        run_direct_mode()


if __name__ == "__main__":
    main()
