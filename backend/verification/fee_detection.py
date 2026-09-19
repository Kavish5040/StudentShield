"""
Fee / Payment Scam Signal Detector — StudentShield
====================================================
backend/verification/fee_detection.py

Implements a deterministic rule-based detector for fee/payment demand language
in job/internship offer text.

IMPORTANT SCOPE NOTE:
  This module flags *signals* — linguistic patterns commonly associated with
  fee-based scams as documented in I4C advisories, PIB press releases, and
  EMSCAD research.  A positive result is a WARNING, not a verdict.
  StudentShield does not declare offers real or fake.

Schema alignment (verification_results table):
  check_type       = "fee_payment_signal"
  status           = "warning" | "pass" | "error"
  score_or_signal  = "fee_requested" | "no_fee_signal" | "insufficient_text"
  source           = "offer_text"

Evidence sources informing the rule vocabulary:
  - I4C Advisory TAU-ADV-004 (Captcha Filling Fraud, Apr 2025)
  - I4C Advisory: Fake Job Offer SMS (Aug 2022)
  - PIB Press Release PRID=1969732 (India Post scam, Aug 2023)
  - AAI scam advisory (Jul 2023)
  - EMSCAD scam language patterns (Vidros et al.)
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Rule catalogue
# Each rule has: id, pattern (compiled regex), description, severity weight
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class _Rule:
    rule_id: str
    pattern: re.Pattern
    description: str
    # 1=strong signal, 0.5=moderate, 0.3=mild
    weight: float


_RAW_RULES: list[tuple[str, str, str, float]] = [
    # --- Direct fee demands ---
    ("FEE_REGISTRATION", r"\bregistration\s+fee\b",
     "Requests a 'registration fee'", 1.0),
    ("FEE_APPLICATION", r"\bapplication\s+fee\b",
     "Requests an 'application fee'", 1.0),
    ("FEE_PROCESSING", r"\bprocessing\s+fee\b",
     "Requests a 'processing fee'", 1.0),
    ("FEE_TRAINING", r"\btraining\s+fee\b",
     "Requests a 'training fee'", 1.0),
    ("FEE_SECURITY_DEPOSIT", r"\bsecurity\s+deposit\b",
     "Requests a 'security deposit'", 1.0),
    ("FEE_KIT", r"\b(kit|uniform|equipment)\s+(fee|charge|cost|deposit)\b",
     "Requests payment for kit/uniform/equipment", 1.0),
    ("FEE_ID_CARD", r"\bid[\s-]?card\s+(fee|charge|deposit)\b",
     "Requests payment for an ID card", 0.8),

    # --- Payment before joining ---
    ("PAY_BEFORE_JOIN", r"\bpay\b.{0,40}\b(before|prior\s+to)\b.{0,30}\b(joining|onboarding|start)\b",
     "Payment demanded before joining/onboarding", 1.0),
    ("PAY_BEFORE_INTERVIEW", r"\bpay\b.{0,40}\b(before|prior\s+to)\b.{0,30}\binterview\b",
     "Payment demanded before the interview", 1.0),
    ("DEPOSIT_REFUNDABLE", r"\b(refundable|fully\s+refundable)\s+deposit\b",
     "Claims deposit is refundable (common scam reassurance)", 0.8),

    # --- UPI / digital payment channels ---
    ("UPI_PAYMENT", r"\b(pay|send|transfer|deposit).{0,50}(upi|gpay|phonepe|paytm|bhim|neft|imps|rtgs)\b",
     "Directs payment via UPI or digital payment channel", 1.0),
    ("UPI_ID_PRESENT", r"\b[a-zA-Z0-9.\-_]{3,}@(okaxis|oksbi|okicici|okhdfcbank|paytm|ybl|ibl|axl|apl|waicici)\b",
     "A UPI payment address (VPA) is present in the text", 0.8),

    # --- Urgency / pressure language ---
    ("URGENCY_DEADLINE", r"\b(last\s+date|deadline|limited\s+seats?|only\s+\d+\s+seats?|hurry|act\s+now|urgent)\b",
     "Urgency or scarcity pressure language", 0.5),
    ("PAY_TO_CONFIRM", r"\b(pay|payment|deposit).{0,30}\b(confirm|secure|reserve|hold)\b.{0,20}\b(seat|offer|position|slot)\b",
     "Payment to confirm/secure a seat or position", 1.0),

    # --- Advance payment / salary advance abuse ---
    # Lookbehind excludes negated contexts: "no advance payment", "not an advance"
    ("ADVANCE_PAYMENT",
     r"(?<!no )(?<!not )(?<!without )\badvance\s+(payment|fee|amount|deposit)\b(?!\s+is\s+(?:not\s+)?required)",
     "Requests an advance payment or fee (not in a negation context)", 0.8),
    ("SALARY_ADVANCE", r"\bsalary\s+advance\b.{0,40}\b(deduct|recover|adjust)\b",
     "Salary advance with deduction clause (wage theft pattern)", 0.8),

    # --- Generic fee/cost references with payment context ---
    # These rules intentionally use a tight window (12 chars) and require
    # proximity between a payment verb and a fee noun to avoid matching
    # negated contexts like "No advance payment is required."
    ("GENERIC_FEE_PAYMENT",
     r"(?<!no )(?<!not )(?<!without )\b(fee|charge|amount)\b.{0,12}\b(pay|transfer|send|deposit)\b",
     "Fee/charge closely followed by payment instruction", 0.3),
    ("GENERIC_PAYMENT_FEE",
     r"(?<!no )(?<!not )(?<!without )\b(pay|transfer|send|deposit)\b.{0,12}\b(fee|charge|amount)\b",
     "Payment instruction closely followed by fee/charge reference", 0.3),
]

# Compile all rules once at module load
_RULES: list[_Rule] = [
    _Rule(
        rule_id=rule_id,
        pattern=re.compile(pattern, re.IGNORECASE | re.DOTALL),
        description=description,
        weight=weight,
    )
    for rule_id, pattern, description, weight in _RAW_RULES
]

# Minimum text length (characters) before analysis is meaningful
_MIN_TEXT_LEN = 30


# ---------------------------------------------------------------------------
# Public result dataclass — mirrors verification_results table columns
# ---------------------------------------------------------------------------

@dataclass
class FeeDetectionResult:
    check_type: str = "fee_payment_signal"
    status: str = "pass"
    score_or_signal: str = "no_fee_signal"
    evidence: str = ""
    source: str = "offer_text"
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "check_type": self.check_type,
            "status": self.status,
            "score_or_signal": self.score_or_signal,
            "evidence": self.evidence,
            "source": self.source,
            "details": self.details,
        }


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def detect_fee_signals(text: str | None) -> FeeDetectionResult:
    """
    Scan offer text for fee/payment scam signals.

    Parameters
    ----------
    text : str or None
        The raw offer text (email body, PDF text, manual input, etc.).

    Returns
    -------
    FeeDetectionResult
        Structured result aligned to the verification_results schema.
        status = "warning"  → one or more fee signals found
        status = "pass"     → no fee signals detected
        status = "warning" with score_or_signal = "insufficient_text"
                            → text too short to analyse meaningfully
    """

    if not text or not text.strip():
        return FeeDetectionResult(
            status="warning",
            score_or_signal="insufficient_text",
            evidence="No offer text was provided — fee/payment analysis could not be performed.",
            details={
                "text_length": 0,
                "rules_matched": [],
                "total_weight": 0.0,
                "note": "Provide offer text via 'input_text' to enable this check.",
            },
        )

    cleaned = text.strip()

    if len(cleaned) < _MIN_TEXT_LEN:
        return FeeDetectionResult(
            status="warning",
            score_or_signal="insufficient_text",
            evidence=(
                f"Offer text is too short ({len(cleaned)} chars) for reliable "
                "fee/payment signal analysis. Provide the full offer text."
            ),
            details={
                "text_length": len(cleaned),
                "rules_matched": [],
                "total_weight": 0.0,
            },
        )

    matched_rules: list[dict[str, Any]] = []

    for rule in _RULES:
        matches = list(rule.pattern.finditer(cleaned))
        if matches:
            # Collect up to 3 matched snippets with context
            snippets: list[str] = []
            for m in matches[:3]:
                start = max(0, m.start() - 20)
                end = min(len(cleaned), m.end() + 20)
                snippet = cleaned[start:end].replace("\n", " ").strip()
                snippets.append(f"'...{snippet}...'")

            matched_rules.append({
                "rule_id": rule.rule_id,
                "description": rule.description,
                "weight": rule.weight,
                "match_count": len(matches),
                "matched_snippets": snippets,
            })

    if not matched_rules:
        return FeeDetectionResult(
            status="pass",
            score_or_signal="no_fee_signal",
            evidence=(
                "No fee or payment demand signals detected in the offer text. "
                "This check passed — absence of fee language is expected in legitimate offers."
            ),
            details={
                "text_length": len(cleaned),
                "rules_matched": [],
                "total_weight": 0.0,
                "rules_evaluated": len(_RULES),
            },
        )

    # Compute combined weight (capped to avoid misleading "scores")
    total_weight = sum(r["weight"] for r in matched_rules)
    strong_signals = [r for r in matched_rules if r["weight"] >= 1.0]

    # Build human-readable evidence summary
    rule_descriptions = "; ".join(r["description"] for r in matched_rules)
    evidence_text = (
        f"Fee/payment demand signals detected ({len(matched_rules)} rule(s) triggered): "
        f"{rule_descriptions}. "
        "IMPORTANT: This is a risk signal, not a verdict. "
        "A positive result means the text contains language commonly associated "
        "with fee-based job scams per I4C / EMSCAD research."
    )

    return FeeDetectionResult(
        status="warning",
        score_or_signal="fee_requested",
        evidence=evidence_text,
        details={
            "text_length": len(cleaned),
            "rules_matched": matched_rules,
            "rules_evaluated": len(_RULES),
            "total_weight": round(total_weight, 2),
            "strong_signal_count": len(strong_signals),
            "disclaimer": (
                "This is a deterministic rule-based signal, not a machine-learning "
                "classification. The presence of fee language is a warning indicator "
                "for further human review — not a definitive scam determination."
            ),
        },
    )
