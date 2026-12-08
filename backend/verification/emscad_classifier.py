"""
EMSCAD Text Model Verification Service
=======================================
backend/verification/emscad_classifier.py

Integrates the trained EMSCAD baseline TF-IDF + Logistic Regression model
as an auxiliary text-similarity risk signal in the StudentShield pipeline.

Boundary & Constraint Notice (PROJECT_RULES.md Section 5):
- This check does NOT declare an offer real or fake.
- It evaluates statistical vocabulary similarity to historical fake job postings (2012-2014).
- It is NOT calibrated for modern Indian recruitment scams (WhatsApp tasks, UPI deposits).
- It must never be used in isolation or presented as definitive proof.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import joblib

from backend.schemas import CheckResult

# Global model cache to avoid re-reading joblib from disk on every HTTP request
_MODEL_CACHE = None
_MODEL_LOAD_ATTEMPTED = False


def _get_model():
    """Lazy-load and cache the fitted baseline model."""
    global _MODEL_CACHE, _MODEL_LOAD_ATTEMPTED
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE

    if _MODEL_LOAD_ATTEMPTED:
        return None

    _MODEL_LOAD_ATTEMPTED = True
    project_root = Path(__file__).resolve().parent.parent.parent
    model_path = project_root / "experiments" / "emscad_baseline" / "model.joblib"

    if model_path.exists():
        try:
            _MODEL_CACHE = joblib.load(model_path)
            return _MODEL_CACHE
        except Exception:
            return None
    return None


def evaluate_text_model_risk(
    input_text: str | None,
    company_name: str | None = None,
) -> CheckResult:
    """
    Evaluate the submitted offer text against the historical EMSCAD scam baseline model.

    Returns a CheckResult categorized under 'text_model'.
    """
    limitations_text = (
        "Statistical bag-of-words model trained on historical EMSCAD (2012-2014) postings. "
        "High false-positive rate on unseen employers (~42.5% false alarms in company-grouped tests). "
        "Does NOT establish validity for modern Indian recruitment scams (e.g., WhatsApp tasks, UPI fees). "
        "Text similarity is an auxiliary risk indicator only, never proof of fraud or authenticity."
    )

    if not input_text or not input_text.strip():
        return CheckResult(
            check_type="emscad_text_classifier",
            category="text_model",
            status="warning",
            score_or_signal="missing_text",
            evidence=(
                "No offer text provided for text-pattern analysis. "
                "Text-similarity risk evaluation cannot be performed."
            ),
            limitations=limitations_text,
            source="emscad_baseline_model",
            details={
                "model_available": _get_model() is not None,
                "input_length": 0,
            },
        )

    clean_text = input_text.strip()
    if len(clean_text) < 40:
        return CheckResult(
            check_type="emscad_text_classifier",
            category="text_model",
            status="inconclusive",
            score_or_signal="insufficient_text",
            evidence=(
                f"Offer text is very short ({len(clean_text)} characters). "
                "Insufficient text to evaluate statistical vocabulary patterns reliably."
            ),
            limitations=limitations_text,
            source="emscad_baseline_model",
            details={
                "input_length": len(clean_text),
                "threshold_minimum": 40,
            },
        )

    pipeline = _get_model()
    if pipeline is None:
        return CheckResult(
            check_type="emscad_text_classifier",
            category="text_model",
            status="inconclusive",
            score_or_signal="model_unavailable",
            evidence=(
                "The EMSCAD text classification model artifact is not loaded on this server. "
                "Skipping auxiliary text-model evaluation."
            ),
            limitations=limitations_text,
            source="emscad_baseline_model",
            details={"model_loaded": False},
        )

    # Reconstruct text matching training format (title + company + description + requirements)
    document = f"{company_name or ''} {clean_text}".strip()

    try:
        predicted_class = int(pipeline.predict([document])[0])
        probabilities = pipeline.predict_proba([document])[0]
        prob_fraud = float(probabilities[1])
        prob_legit = float(probabilities[0])

        is_high_risk = prob_fraud >= 0.50

        if is_high_risk:
            status = "warning"
            score_or_signal = "fraud_pattern_detected"
            evidence = (
                f"Text patterns exhibit statistical similarity to historical fraudulent job postings "
                f"(fraud risk score: {prob_fraud:.1%}). Common scam vocabulary or phrasing detected."
            )
        else:
            status = "pass"
            score_or_signal = "benign_pattern"
            evidence = (
                f"Text patterns do not show strong statistical similarity to historical EMSCAD scam postings "
                f"(fraud score: {prob_fraud:.1%}, legitimate score: {prob_legit:.1%})."
            )

        return CheckResult(
            check_type="emscad_text_classifier",
            category="text_model",
            status=status,
            score_or_signal=score_or_signal,
            evidence=evidence,
            limitations=limitations_text,
            source="emscad_baseline_model (TF-IDF + Logistic Regression)",
            details={
                "fraud_probability": round(prob_fraud, 4),
                "legitimate_probability": round(prob_legit, 4),
                "predicted_class": predicted_class,
                "model_type": "LogisticRegression(balanced)",
                "dataset_provenance": "EMSCAD (Employment Scam Aegean Dataset 2012-2014)",
            },
        )

    except Exception as err:
        return CheckResult(
            check_type="emscad_text_classifier",
            category="text_model",
            status="error",
            score_or_signal="inference_error",
            evidence=f"Inference error during text evaluation: {str(err)}",
            limitations=limitations_text,
            source="emscad_baseline_model",
            details={"error": str(err)},
        )
