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
from backend.verification.emscad_classifier import evaluate_text_model_risk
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
        category="unavailable",
        status="not_implemented",
        score_or_signal="not_implemented",
        evidence=(
            f"The '{check_type}' check is not implemented in this version "
            f"(~30% review build). {reason}"
        ),
        limitations="Feature scheduled for future Phase 1 milestone. Skipped in current build.",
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
      - results categorized into deterministic, text_model, external_evidence, and unavailable
      - explicit limitations for each check
      - a summary (signals_detected, checks_run, checks_not_implemented)

    Does NOT return a final scam verdict or claim company legitimacy from format checks.
    """

    checks: list[CheckResult] = []

    # ------------------------------------------------------------------
    # 1. DETERMINISTIC CHECKS: Rule-based regex and offline math
    # ------------------------------------------------------------------
    # 1A. Fee / Payment demand signal
    fee_dict = detect_fee_signals(request.input_text).to_dict()
    fee_dict["category"] = "deterministic"
    fee_dict["limitations"] = (
        "Deterministic regex pattern scanning for known recruitment fee phrases "
        "(e.g., registration fee, security deposit, UPI payment requests). "
        "Disguised or off-platform payment solicitations may not be detected."
    )
    checks.append(CheckResult(**fee_dict))

    # 1B. GSTIN offline format & checksum validation
    gstin_dict = verify_gstin(request.gstin).to_dict()
    gstin_dict["category"] = "deterministic"
    gstin_dict["limitations"] = (
        "Offline mathematical checksum (Luhn mod-36) and format structure check only. "
        "A valid GSTIN does NOT prove company authorization, business legitimacy, or active tax status. "
        "Scammers frequently copy legitimate public GSTINs onto fraudulent offer letters."
    )
    checks.append(CheckResult(**gstin_dict))

    # ------------------------------------------------------------------
    # 2. TEXT-MODEL RISK: EMSCAD baseline text-similarity classifier
    # ------------------------------------------------------------------
    text_model_result = evaluate_text_model_risk(
        input_text=request.input_text,
        company_name=request.company_name,
    )
    checks.append(text_model_result)

    # ------------------------------------------------------------------
    # 3. EXTERNALLY VERIFIED EVIDENCE: Transparent status (no fabrication)
    # ------------------------------------------------------------------
    checks.append(CheckResult(
        check_type="external_registry_verification",
        category="external_evidence",
        status="inconclusive",
        score_or_signal="unverified_offline_build",
        evidence=(
            "No live government registry lookups (MCA Company Master Data) or live domain WHOIS queries "
            "were executed in this offline review build. The claimed company identity is unverified."
        ),
        limitations=(
            "Live registrar and MCA verification are scheduled for subsequent Phase 1 milestones. "
            "StudentShield does not fabricate company registration records or external facts."
        ),
        source="mca_and_whois_stubs",
        details={
            "mca_status": "unverified",
            "whois_status": "unverified",
            "live_lookups_performed": False,
        },
    ))

    # ------------------------------------------------------------------
    # 4. UNAVAILABLE CHECKS: Future Phase 1 Roadmap checks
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
    # Build categorized checks dictionary
    # ------------------------------------------------------------------
    categorized_checks = {
        "deterministic_checks": [c for c in checks if c.category == "deterministic"],
        "text_model_risk": [c for c in checks if c.category == "text_model"],
        "externally_verified_evidence": [c for c in checks if c.category == "external_evidence"],
        "unavailable_checks": [c for c in checks if c.category == "unavailable"],
    }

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
            "This decision-support report surfaces risk signals from deterministic rules, "
            "offline mathematical checksums, and experimental text-similarity models. "
            "No external government registry queries were run. "
            "A valid GSTIN or format check does NOT prove an offer is authentic. "
            "No final verdict is provided — the student makes the final decision."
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
        categorized_checks=categorized_checks,
        summary=summary,
    )

