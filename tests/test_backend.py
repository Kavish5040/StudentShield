"""
Tests — StudentShield backend
==============================
tests/test_backend.py

Covers all test requirements from the implementation specification:

GROUP A: API endpoint tests (via httpx TestClient)
  - GET /health
  - POST /api/verify — full valid request
  - POST /api/verify — only input_text
  - POST /api/verify — empty/minimal request

GROUP B: Fee / payment signal detection
  - Known fee-request text triggers warning
  - UPI payment text triggers warning
  - Security deposit text triggers warning
  - Benign offer text returns pass
  - None / empty text returns insufficient_text warning
  - Short text returns insufficient_text warning

GROUP C: GSTIN validation
  - Valid GSTIN (known-good) → pass / valid_checksum
  - Invalid checksum → fail / invalid_checksum
  - Invalid format → fail / invalid_format
  - Malformed (garbage) → fail / invalid_format
  - None → warning / missing_gstin
  - Empty string → warning / missing_gstin

GROUP D: Response structure invariants
  - Response never contains a "scam_probability" or "verdict" key
  - All not_implemented checks are listed in every response
  - Summary counts are consistent
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.verification.fee_detection import detect_fee_signals
from backend.verification.gstin import verify_gstin

client = TestClient(app)


# ===========================================================================
# GROUP A — API endpoint tests
# ===========================================================================

class TestHealthEndpoint:
    def test_health_returns_200(self):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_body_is_ok(self):
        response = client.get("/health")
        assert response.json() == {"status": "ok"}

    def test_health_content_type_json(self):
        response = client.get("/health")
        assert "application/json" in response.headers["content-type"]


class TestVerifyEndpoint:
    def test_full_valid_request_returns_200(self):
        payload = {
            "input_text": (
                "Dear Candidate, You are selected for a Data Entry role at TechWorks. "
                "Please pay a ₹500 registration fee via UPI: pay@techworks. "
                "Limited seats — act now!"
            ),
            "company_name": "TechWorks India",
            "website": "https://techworks-india.in",
            "email": "hr@techworks-india.in",
            "phone": "+919876543210",
            "upi": "pay@techworks",
            "gstin": "27AAPFU0939F1ZV",
        }
        response = client.post("/api/verify", json=payload)
        assert response.status_code == 200

    def test_full_valid_request_response_structure(self):
        payload = {
            "input_text": "Pay ₹500 registration fee via UPI before joining.",
            "gstin": "27AAPFU0939F1ZV",
        }
        body = client.post("/api/verify", json=payload).json()
        assert "request" in body
        assert "checks" in body
        assert "summary" in body

    def test_only_input_text_returns_200(self):
        payload = {
            "input_text": (
                "Congratulations! You have been selected. "
                "Please pay a refundable security deposit of ₹2,000 to confirm your slot."
            )
        }
        response = client.post("/api/verify", json=payload)
        assert response.status_code == 200

    def test_only_input_text_triggers_fee_warning(self):
        payload = {
            "input_text": (
                "Pay registration fee of ₹999 before interview to confirm your seat."
            )
        }
        body = client.post("/api/verify", json=payload).json()
        checks = body["checks"]
        fee_check = next(c for c in checks if c["check_type"] == "fee_payment_signal")
        assert fee_check["status"] == "warning"
        assert fee_check["score_or_signal"] == "fee_requested"

    def test_empty_request_returns_200(self):
        response = client.post("/api/verify", json={})
        assert response.status_code == 200

    def test_minimal_request_has_all_check_types(self):
        body = client.post("/api/verify", json={}).json()
        check_types = {c["check_type"] for c in body["checks"]}
        expected = {
            "fee_payment_signal", "gstin",
            "emscad_text_classifier", "external_registry_verification",
            "mca", "email_domain", "domain_age",
            "scam_language", "phone", "upi", "graph_cluster",
        }
        assert expected == check_types


    def test_summary_counts_consistent(self):
        body = client.post("/api/verify", json={}).json()
        summary = body["summary"]
        checks = body["checks"]
        implemented = [c for c in checks if c["status"] != "not_implemented"]
        not_implemented = [c for c in checks if c["status"] == "not_implemented"]
        assert summary["checks_run"] == len(implemented)
        assert summary["checks_not_implemented"] == len(not_implemented)

    def test_no_scam_verdict_in_response(self):
        """StudentShield must NOT produce final verdict fields at the top level."""
        payload = {
            "input_text": (
                "Pay \u20b9500 registration fee now! UPI: scammer@paytm. Urgent!"
            )
        }
        body = client.post("/api/verify", json=payload).json()
        # Forbidden keys must NOT appear at the top level or in summary keys
        top_level_keys = set(body.keys())
        summary_keys = set(body.get("summary", {}).keys())
        all_response_keys = top_level_keys | summary_keys
        forbidden = {"scam_probability", "is_scam", "verdict", "final_score", "is_fraud"}
        intersection = forbidden & all_response_keys
        assert not intersection, (
            f"Forbidden verdict keys found in response structure: {intersection}"
        )

    def test_not_implemented_checks_listed_explicitly(self):
        body = client.post("/api/verify", json={}).json()
        not_impl = [c for c in body["checks"] if c["status"] == "not_implemented"]
        ni_types = {c["check_type"] for c in not_impl}
        assert "mca" in ni_types
        assert "email_domain" in ni_types
        assert "domain_age" in ni_types
        assert "graph_cluster" in ni_types


# ===========================================================================
# GROUP B — Fee / payment detection unit tests
# ===========================================================================

class TestFeeDetectionKnownFeeLanguage:
    def test_registration_fee_triggers_warning(self):
        result = detect_fee_signals(
            "Please pay a registration fee of ₹500 to confirm your application."
        )
        assert result.status == "warning"
        assert result.score_or_signal == "fee_requested"

    def test_security_deposit_triggers_warning(self):
        result = detect_fee_signals(
            "A refundable security deposit of ₹2,000 is required before onboarding."
        )
        assert result.status == "warning"
        assert result.score_or_signal == "fee_requested"

    def test_upi_payment_request_triggers_warning(self):
        result = detect_fee_signals(
            "Send ₹999 via UPI to complete your registration. UPI ID: hr@paytm"
        )
        assert result.status == "warning"
        assert result.score_or_signal == "fee_requested"

    def test_processing_fee_triggers_warning(self):
        result = detect_fee_signals(
            "Kindly transfer the processing fee of Rs.750 via NEFT before Friday."
        )
        assert result.status == "warning"
        assert result.score_or_signal == "fee_requested"

    def test_training_fee_triggers_warning(self):
        result = detect_fee_signals(
            "You must pay a training fee of ₹1,500 before the induction session."
        )
        assert result.status == "warning"
        assert result.score_or_signal == "fee_requested"

    def test_pay_before_joining_triggers_warning(self):
        result = detect_fee_signals(
            "Pay ₹999 before joining to reserve your position at our company."
        )
        assert result.status == "warning"
        assert result.score_or_signal == "fee_requested"

    def test_matched_rules_are_listed_in_details(self):
        result = detect_fee_signals(
            "Pay registration fee via UPI. Urgent — only 3 seats left!"
        )
        assert "rules_matched" in result.details
        assert len(result.details["rules_matched"]) > 0

    def test_evidence_contains_disclaimer(self):
        """Evidence text must remind the user this is a signal, not a verdict."""
        result = detect_fee_signals("Pay registration fee now.")
        assert "signal" in result.evidence.lower() or "warning" in result.evidence.lower()


class TestFeeDetectionBenignText:
    BENIGN_TEXTS = [
        (
            "We are pleased to offer you the position of Software Engineer at "
            "Infosys Ltd. Your start date is 1st October 2024. Please bring your "
            "original documents on the first day. No advance payment is required."
        ),
        (
            "Dear Applicant, Thank you for attending the interview. "
            "We will share the offer letter via email within 5 working days. "
            "There are no charges associated with this offer."
        ),
        (
            "Congratulations on your selection to the Summer Research Internship "
            "at IIT Madras. A stipend of ₹10,000 per month will be provided. "
            "Please report to the department office on June 1st."
        ),
    ]

    @pytest.mark.parametrize("text", BENIGN_TEXTS)
    def test_benign_text_returns_pass(self, text):
        result = detect_fee_signals(text)
        assert result.status == "pass"
        assert result.score_or_signal == "no_fee_signal"

    def test_benign_score_signal_is_no_fee_signal(self):
        result = detect_fee_signals(
            "Your application has been shortlisted. Interview scheduled for Monday."
        )
        assert result.score_or_signal == "no_fee_signal"


class TestFeeDetectionEdgeCases:
    def test_none_text_returns_insufficient_text(self):
        result = detect_fee_signals(None)
        assert result.status == "warning"
        assert result.score_or_signal == "insufficient_text"

    def test_empty_string_returns_insufficient_text(self):
        result = detect_fee_signals("")
        assert result.status == "warning"
        assert result.score_or_signal == "insufficient_text"

    def test_whitespace_only_returns_insufficient_text(self):
        result = detect_fee_signals("   \n\t  ")
        assert result.status == "warning"
        assert result.score_or_signal == "insufficient_text"

    def test_very_short_text_returns_insufficient_text(self):
        result = detect_fee_signals("Hi!")
        assert result.status == "warning"
        assert result.score_or_signal == "insufficient_text"

    def test_check_type_is_fee_payment_signal(self):
        result = detect_fee_signals("Pay registration fee now.")
        assert result.check_type == "fee_payment_signal"

    def test_source_is_offer_text(self):
        result = detect_fee_signals("Pay registration fee now.")
        assert result.source == "offer_text"


# ===========================================================================
# GROUP C — GSTIN validation unit tests
# ===========================================================================

class TestGSTINValid:
    # Known-good GSTINs (format + checksum verified by _compute_check_digit)
    # All three pass the Luhn mod-36 algorithm implemented in gstin.py
    VALID_GSTINS = [
        "27AAPFU0939F1ZV",   # Maharashtra — verified check digit = V
        "33AABCU9603R1ZU",   # Tamil Nadu — check digit computed as U
        "07AAACR5055K1Z9",   # Delhi — check digit computed as 9
    ]

    @pytest.mark.parametrize("gstin", VALID_GSTINS)
    def test_valid_gstin_returns_pass(self, gstin):
        result = verify_gstin(gstin)
        assert result.status == "pass", (
            f"Expected pass for '{gstin}', got {result.status}: {result.evidence}"
        )

    @pytest.mark.parametrize("gstin", VALID_GSTINS)
    def test_valid_gstin_signal_is_valid_checksum(self, gstin):
        result = verify_gstin(gstin)
        assert result.score_or_signal == "valid_checksum"

    def test_valid_gstin_details_include_checksum_true(self):
        result = verify_gstin("27AAPFU0939F1ZV")
        assert result.details["checksum_valid"] is True
        assert result.details["format_valid"] is True

    def test_valid_gstin_registry_is_not_implemented(self):
        """Even for a passing GSTIN, registry lookup must be NOT_IMPLEMENTED."""
        result = verify_gstin("27AAPFU0939F1ZV")
        assert result.details["registry_lookup"] == "NOT_IMPLEMENTED"

    def test_valid_gstin_evidence_has_caveat(self):
        """Evidence must mention that registry verification is not done."""
        result = verify_gstin("27AAPFU0939F1ZV")
        assert "NOT" in result.evidence or "not implemented" in result.evidence.lower()


class TestGSTINInvalidChecksum:
    def test_bad_check_digit_returns_fail(self):
        # 27AAPFU0939F1ZV is valid; change last char to break checksum
        result = verify_gstin("27AAPFU0939F1ZX")
        assert result.status == "fail"

    def test_bad_check_digit_signal(self):
        result = verify_gstin("27AAPFU0939F1ZX")
        assert result.score_or_signal == "invalid_checksum"

    def test_bad_check_digit_details(self):
        result = verify_gstin("27AAPFU0939F1ZX")
        assert result.details["checksum_valid"] is False
        assert result.details["format_valid"] is True

    def test_bad_check_digit_evidence_mentions_checksum(self):
        result = verify_gstin("27AAPFU0939F1ZX")
        assert "checksum" in result.evidence.lower() or "check digit" in result.evidence.lower()


class TestGSTINInvalidFormat:
    INVALID_FORMAT_CASES = [
        "123456789",           # too short (9 chars)
        "ABCDEFGHIJKLMNO",    # 15 chars but no digit state code
        "00AAPFU0939F1ZV",    # state code 00 is not a valid Indian state
        "27AAPFU0939F1Z",     # 14 chars, missing check digit
        # Note: "27aapfu0939f1zv" is NOT included here — after normalization
        # to uppercase it becomes 27AAPFU0939F1ZV which PASSES format+checksum.
        # Lowercase input is a valid way to submit a GSTIN.
        "27AAPFU0939F1Z!",    # 15 chars but contains invalid character '!'
    ]

    @pytest.mark.parametrize("gstin", INVALID_FORMAT_CASES)
    def test_invalid_format_returns_fail(self, gstin):
        result = verify_gstin(gstin)
        # Should be either invalid_format or invalid_checksum, never pass
        assert result.status == "fail", (
            f"Expected fail for '{gstin}', got {result.status}"
        )

    def test_invalid_format_signal(self):
        result = verify_gstin("NOTGSTIN")
        assert result.score_or_signal == "invalid_format"

    def test_invalid_format_details_format_false(self):
        result = verify_gstin("123456789")
        assert result.details["format_valid"] is False


class TestGSTINMissing:
    def test_none_returns_warning(self):
        result = verify_gstin(None)
        assert result.status == "warning"

    def test_empty_string_returns_warning(self):
        result = verify_gstin("")
        assert result.status == "warning"

    def test_whitespace_returns_warning(self):
        result = verify_gstin("   ")
        assert result.status == "warning"

    def test_missing_signal_is_missing_gstin(self):
        result = verify_gstin(None)
        assert result.score_or_signal == "missing_gstin"

    def test_missing_details_include_null_fields(self):
        result = verify_gstin(None)
        assert result.details["format_valid"] is None
        assert result.details["checksum_valid"] is None
        assert result.details["registry_lookup"] == "NOT_IMPLEMENTED"


class TestGSTINCheckType:
    def test_check_type_is_always_gstin(self):
        for gstin_val in [None, "", "NOTGSTIN", "27AAPFU0939F1ZV"]:
            result = verify_gstin(gstin_val)
            assert result.check_type == "gstin"


# ===========================================================================
# GROUP E — Evidence-Based Report & Categorization Tests
# ===========================================================================

class TestEvidenceBasedReport:
    """Tests for the transparent, categorized verification report contract."""

    def test_response_contains_four_categories(self):
        payload = {
            "input_text": "Selected for remote role. Pay ₹500 verification fee.",
            "company_name": "Apex India",
            "gstin": "27AAPFU0939F1ZV",
        }
        response = client.post("/api/verify", json=payload)
        assert response.status_code == 200
        body = response.json()
        assert "categorized_checks" in body

        cats = body["categorized_checks"]
        assert "deterministic_checks" in cats
        assert "text_model_risk" in cats
        assert "externally_verified_evidence" in cats
        assert "unavailable_checks" in cats

        # Deterministic checks contains fee detection and GSTIN
        det_types = {c["check_type"] for c in cats["deterministic_checks"]}
        assert "fee_payment_signal" in det_types
        assert "gstin" in det_types

        # Text model contains emscad_text_classifier
        tm_types = {c["check_type"] for c in cats["text_model_risk"]}
        assert "emscad_text_classifier" in tm_types

        # External evidence contains external_registry_verification
        ext_types = {c["check_type"] for c in cats["externally_verified_evidence"]}
        assert "external_registry_verification" in ext_types

    def test_all_executed_checks_contain_explicit_limitations(self):
        payload = {
            "input_text": (
                "Congratulations! We are pleased to offer you the position of Junior Analyst. "
                "No payment or fee is required. Please sign the attached contract."
            ),
            "gstin": "27AAPFU0939F1ZV",
        }
        body = client.post("/api/verify", json=payload).json()
        executed = [c for c in body["checks"] if c["status"] != "not_implemented"]

        for check in executed:
            assert "limitations" in check
            assert len(check["limitations"].strip()) > 20, (
                f"Check '{check['check_type']}' is missing an explicit limitations disclosure."
            )

    def test_valid_gstin_does_not_claim_company_legitimacy(self):
        """A valid GSTIN checksum confirms format math, but never claims authentic offer."""
        payload = {"gstin": "27AAPFU0939F1ZV"}
        body = client.post("/api/verify", json=payload).json()
        gstin_check = next(c for c in body["checks"] if c["check_type"] == "gstin")

        assert gstin_check["status"] == "pass"
        # Check limitations explicitly warns that valid GSTIN is not proof of authenticity
        assert "does NOT prove" in gstin_check["limitations"]
        assert "authorization" in gstin_check["limitations"].lower()

    def test_external_verification_transparent_no_fabrication(self):
        """StudentShield must report inconclusive rather than fabricating live registry checks."""
        body = client.post("/api/verify", json={"company_name": "TCS Ltd"}).json()
        ext_check = next(
            c for c in body["checks"] if c["check_type"] == "external_registry_verification"
        )
        assert ext_check["status"] == "inconclusive"
        assert ext_check["category"] == "external_evidence"
        assert ext_check["details"]["live_lookups_performed"] is False
        assert "No live government registry lookups" in ext_check["evidence"]

    def test_emscad_text_classifier_flags_scam_pattern(self):
        """Obvious urgent wire transfer scam text should trigger a warning with probability score."""
        payload = {
            "input_text": (
                "URGENT HIRING: Earn $4,000 weekly working from home! No experience required. "
                "Immediate hire upon direct deposit. You will receive cashier checks, process wire transfers, "
                "and forward funds via Western Union."
            )
        }
        body = client.post("/api/verify", json=payload).json()
        tm_check = next(
            c for c in body["checks"] if c["check_type"] == "emscad_text_classifier"
        )
        assert tm_check["category"] == "text_model"
        assert tm_check["status"] == "warning"
        assert tm_check["score_or_signal"] == "fraud_pattern_detected"
        assert "fraud_probability" in tm_check["details"]
        assert tm_check["details"]["fraud_probability"] > 0.50
        assert "emscad" in tm_check["limitations"].lower()
        assert "not establish validity for modern indian recruitment scams" in tm_check["limitations"].lower()

    def test_emscad_text_classifier_handles_benign_text(self):
        """Benign software engineering offer text should pass the text model."""
        payload = {
            "input_text": (
                "Acme Software Engineering Internship. We are seeking a student developer "
                "to assist with automated testing, documentation, and Python scripts. "
                "Requirements: familiarity with Git, basic Python programming, and team collaboration."
            )
        }
        body = client.post("/api/verify", json=payload).json()
        tm_check = next(
            c for c in body["checks"] if c["check_type"] == "emscad_text_classifier"
        )
        assert tm_check["category"] == "text_model"
        assert tm_check["status"] == "pass"
        assert tm_check["score_or_signal"] == "benign_pattern"

