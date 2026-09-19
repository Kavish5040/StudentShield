"""
Verification service — StudentShield backend
============================================
backend/verification/service.py

Orchestrates all available checks for a VerifyRequest.
Checks that are not yet implemented are listed explicitly rather than omitted,
so the response always tells the caller what was and was not analysed.

Check catalogue (Phase 1, per PROJECT_RULES.md §3):

IMPLEMENTED (this version):
  ✅ fee_payment_signal   — deterministic rule-based text analysis
  ✅ gstin                — offline format + Luhn mod-36 checksum

NOT IMPLEMENTED (future phases):
  ❌ mca                  — MCA Company Master Data registry lookup
  ❌ email_domain         — email-vs-website domain mismatch
  ❌ domain_age           — WHOIS domain age check
  ❌ scam_language        — Nemotron LLM scam-language flagging
  ❌ phone                — phone number parsing / carrier lookup
  ❌ upi                  — UPI VPA format / known-fraudulent list check
  ❌ graph_cluster        — Neo4j shared-identifier cluster lookup
"""

from __future__ import annotations

from typing import Any

from backend.schemas import CheckResult, VerifyRequest, VerifyResponse, VerifySummary
from backend.verification.fee_detection import detect_fee_signals
from backend.verification.gstin import verify_gstin


# ---------------------------------------------------------------------------
# Stub factory for NOT_IMPLEMENTED checks
# ---------------------------------------------------------------------------

def _not_implemented_check(
    check_type: str,
    reason: str,
) -> CheckResult:
    return CheckResult(
        check_type=check_type,
        status="not_implemented",
        score_or_signal="not_implemented",
        evidence=(
            f"The '{check_type}' check is not implemented in this version "
            f"(~30% review build). {reason}"
        ),
        source="not_implemented",
        details={"roadmap_phase": "Phase 1 — pending implementation"},
    )


# ---------------------------------------------------------------------------
# Main service function
# ---------------------------------------------------------------------------

def run_verification(request: VerifyRequest) -> VerifyResponse:
    """
    Execute all available verification checks against the submitted offer data.

    Returns a VerifyResponse with:
      - results for every check that ran (status ≠ not_implemented)
      - explicit stubs for every Phase 1 check that is not yet implemented
      - a summary (signals_detected, checks_run, checks_not_implemented)

    Does NOT return a final scam verdict.
    """

    checks: list[CheckResult] = []

    # ------------------------------------------------------------------
    # 1. FEE / PAYMENT SIGNAL — analyses input_text
    # ------------------------------------------------------------------
    fee_result = detect_fee_signals(request.input_text)
    checks.append(CheckResult(**fee_result.to_dict()))

    # ------------------------------------------------------------------
    # 2. GSTIN VALIDATION — offline only
    # ------------------------------------------------------------------
    gstin_result = verify_gstin(request.gstin)
    checks.append(CheckResult(**gstin_result.to_dict()))

    # ------------------------------------------------------------------
    # NOT IMPLEMENTED — listed explicitly so callers know what's missing
    # ------------------------------------------------------------------
    checks.append(_not_implemented_check(
        "mca",
        "MCA Company Master Data import into Supabase is pending. "
        "When implemented, this check will match 'company_name' against "
        "the offline MCA registry snapshot.",
    ))
    checks.append(_not_implemented_check(
        "email_domain",
        "Email-vs-website domain mismatch check is pending. "
        "Requires both 'email' and 'website' fields.",
    ))
    checks.append(_not_implemented_check(
        "domain_age",
        "WHOIS domain age check is pending (python-whois integration). "
        "Requires 'website' field.",
    ))
    checks.append(_not_implemented_check(
        "scam_language",
        "Nemotron LLM scam-language flagging is pending. "
        "Requires NVIDIA Nemotron API integration.",
    ))
    checks.append(_not_implemented_check(
        "phone",
        "Phone number parsing / carrier lookup is pending "
        "(phonenumbers library integration).",
    ))
    checks.append(_not_implemented_check(
        "upi",
        "UPI VPA format validation and known-fraudulent VPA lookup is pending.",
    ))
    checks.append(_not_implemented_check(
        "graph_cluster",
        "Neo4j shared-identifier cluster lookup is pending. "
        "This is the Scam Network Intelligence feature.",
    ))

    # ------------------------------------------------------------------
    # Build summary
    # ------------------------------------------------------------------
    implemented = [c for c in checks if c.status != "not_implemented"]
    not_implemented = [c for c in checks if c.status == "not_implemented"]
    signals = [c for c in implemented if c.status in ("warning", "fail")]

    summary = VerifySummary(
        signals_detected=len(signals),
        checks_run=len(implemented),
        checks_not_implemented=len(not_implemented),
        note=(
            "This is an initial ~30% review build of StudentShield. "
            "Only fee/payment signal detection and GSTIN offline validation "
            "are implemented. Nine additional Phase 1 checks are pending. "
            "No final scam verdict is provided — StudentShield flags risk signals; "
            "the student makes the final decision."
        ),
    )

    # Echo non-null request fields (never echo raw text in full — truncate at 200 chars)
    request_echo: dict[str, Any] = {}
    if request.input_text:
        request_echo["input_text_length"] = len(request.input_text)
        request_echo["input_text_preview"] = request.input_text[:200] + (
            "..." if len(request.input_text) > 200 else ""
        )
    if request.company_name:
        request_echo["company_name"] = request.company_name
    if request.website:
        request_echo["website"] = request.website
    if request.email:
        request_echo["email"] = request.email
    if request.phone:
        request_echo["phone"] = request.phone
    if request.upi:
        request_echo["upi"] = request.upi
    if request.gstin:
        request_echo["gstin"] = request.gstin

    return VerifyResponse(
        request=request_echo,
        checks=checks,
        summary=summary,
    )
