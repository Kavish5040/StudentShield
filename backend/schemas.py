"""
Pydantic request/response schemas — StudentShield backend
==========================================================
backend/schemas.py

These schemas define the contract for POST /api/verify.
They are designed to stay in sync with the verification_results table in
supabase/migrations/001_initial_schema.sql.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request
# ---------------------------------------------------------------------------

class VerifyRequest(BaseModel):
    """
    All fields are optional — the caller may provide any subset.
    At least one field should be non-empty for a meaningful analysis,
    but the API accepts empty/minimal requests gracefully.
    """

    input_text: str | None = Field(
        default=None,
        description=(
            "Raw offer text — email body, PDF content, or manual paste. "
            "Required for fee/payment signal detection and scam-language analysis."
        ),
        examples=["Congratulations! You have been selected. Pay ₹500 registration fee via UPI."],
    )
    company_name: str | None = Field(
        default=None,
        description="Claimed company/organisation name from the offer.",
        examples=["Acme Internships Pvt Ltd"],
    )
    website: str | None = Field(
        default=None,
        description="Website URL mentioned in the offer.",
        examples=["https://acme-internships.in"],
    )
    email: str | None = Field(
        default=None,
        description="Sender or contact email address from the offer.",
        examples=["hr@acme-internships.in"],
    )
    phone: str | None = Field(
        default=None,
        description="Phone number mentioned in the offer.",
        examples=["+91 98765 43210"],
    )
    upi: str | None = Field(
        default=None,
        description="UPI VPA (Virtual Payment Address) mentioned in the offer.",
        examples=["acmehr@paytm"],
    )
    gstin: str | None = Field(
        default=None,
        description="GSTIN claimed by the offering company.",
        examples=["27AAPFU0939F1ZV"],
    )

    model_config = {"json_schema_extra": {
        "examples": [
            {
                "input_text": (
                    "Dear Candidate, Congratulations! You have been shortlisted for the "
                    "Data Entry Internship at TechWorks India. Please pay a refundable "
                    "security deposit of ₹1,500 via UPI (pay@techworks) before your "
                    "joining date. Limited seats only — act now!"
                ),
                "company_name": "TechWorks India",
                "gstin": "27AAPFU0939F1ZV",
            }
        ]
    }}


# ---------------------------------------------------------------------------
# Individual check result — mirrors verification_results table columns
# ---------------------------------------------------------------------------

class CheckResult(BaseModel):
    """
    Mirrors a row in the verification_results table.

    check_type       : identifies which check produced this result
    category         : "deterministic" | "text_model" | "external_evidence" | "unavailable"
    status           : "pass" | "fail" | "warning" | "inconclusive" | "error" | "not_implemented"
    score_or_signal  : discrete signal code (never a fabricated probability)
    evidence         : human-readable explanation of the finding
    limitations      : explicit boundaries/caveats of this check (why it cannot prove legitimacy)
    source           : where the evidence came from
    details          : structured supplementary data (rule matches, etc.)
    """

    check_type: str
    category: str = Field(
        default="deterministic",
        description="Check category: 'deterministic', 'text_model', 'external_evidence', or 'unavailable'."
    )
    status: str
    score_or_signal: str
    evidence: str
    limitations: str = Field(
        default="",
        description="Explicit caveats and boundary conditions for this check."
    )
    source: str
    details: dict[str, Any] = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Response summary
# ---------------------------------------------------------------------------

class VerifySummary(BaseModel):
    signals_detected: int = Field(
        description="Number of checks that returned 'warning' or 'fail'."
    )
    checks_run: int = Field(
        description="Total checks that actually executed against the provided input."
    )
    checks_not_implemented: int = Field(
        description="Number of checks skipped because the feature is not yet implemented."
    )
    note: str = Field(
        description="Human-readable caveats about this result."
    )


# ---------------------------------------------------------------------------
# Full response
# ---------------------------------------------------------------------------

class VerifyResponse(BaseModel):
    """
    Full structured response for POST /api/verify.

    Deliberately does NOT include a final scam verdict or probability score.
    Per StudentShield project principles (PROJECT_RULES.md §5), this tool
    flags risk signals — the student makes the final call.
    """

    request: dict[str, Any] = Field(
        description="Echo of the non-null fields that were submitted."
    )
    checks: list[CheckResult] = Field(
        description="Ordered list of check results (run + not-implemented)."
    )
    categorized_checks: dict[str, list[CheckResult]] = Field(
        default_factory=dict,
        description="Checks partitioned into deterministic, text_model, external_evidence, and unavailable."
    )
    summary: VerifySummary

