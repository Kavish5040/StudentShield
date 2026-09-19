"""
GSTIN Verification Module — StudentShield
==========================================
Person 1 / Verification track  (backend/verification/gstin.py)

Implements:
  1. Normalization     — strip whitespace, uppercase
  2. Format validation — regex per official GST portal specification
  3. Checksum validation — Luhn mod-36 algorithm (officially published by GSTN)

Does NOT perform live registry lookup.  Registry verification is explicitly
marked NOT_IMPLEMENTED until an approved offline MCA / GST dataset is loaded.

Reference for the checksum algorithm:
  GSTN technical specification — the check digit is computed using a
  modified Luhn algorithm over a 36-character set (0-9 + A-Z).

Schema alignment:
  check_type  = "gstin"
  status      = "pass" | "fail" | "warning" | "error"
  score_or_signal = "valid_checksum" | "invalid_format" | "invalid_checksum"
                  | "missing_gstin"
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Official GSTIN regex: 2-digit state code + 10-char PAN + 1 entity number
# + 1 'Z' + 1 check digit
GSTIN_REGEX = re.compile(
    r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
)

# 36-char set used by the Luhn mod-36 algorithm (0..9 then A..Z)
_CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_CHAR_VALUE: dict[str, int] = {ch: idx for idx, ch in enumerate(_CHARSET)}

VALID_STATE_CODES = {
    "01", "02", "03", "04", "05", "06", "07", "08", "09", "10",
    "11", "12", "13", "14", "15", "16", "17", "18", "19", "20",
    "21", "22", "23", "24", "25", "26", "27", "28", "29", "30",
    "31", "32", "33", "34", "35", "36", "37", "38",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _normalize(raw: str) -> str:
    """Strip whitespace, hyphens, convert to uppercase."""
    return raw.strip().replace(" ", "").replace("-", "").upper()


def _compute_check_digit(gstin14: str) -> str:
    """
    Compute the expected check digit for the first 14 characters of a GSTIN.

    Algorithm (published by GSTN):
      1. Assign each character a value: 0-9 → 0-9, A-Z → 10-35.
      2. Multiply alternate character values by 1 or 2 (starting index 0 → factor 1).
      3. For each product, add (product // 36) + (product % 36).
      4. Sum all those reduced values.
      5. remainder = sum % 36
      6. check_digit = (36 - remainder) % 36, encoded back to the charset.
    """
    total = 0
    for idx, ch in enumerate(gstin14):
        val = _CHAR_VALUE[ch]
        product = val * (1 if idx % 2 == 0 else 2)
        total += (product // 36) + (product % 36)
    remainder = total % 36
    check_val = (36 - remainder) % 36
    return _CHARSET[check_val]


# ---------------------------------------------------------------------------
# Public result dataclass — mirrors verification_results table columns
# ---------------------------------------------------------------------------

@dataclass
class GSTINCheckResult:
    check_type: str = "gstin"
    status: str = "error"
    score_or_signal: str = ""
    evidence: str = ""
    source: str = "offline_validation"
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

def verify_gstin(raw_gstin: str | None) -> GSTINCheckResult:
    """
    Run all available offline GSTIN checks and return a structured result.

    Parameters
    ----------
    raw_gstin : str or None
        The raw GSTIN string provided by the user (may be None or empty).

    Returns
    -------
    GSTINCheckResult
        Structured verification result aligned to the verification_results
        table schema.
    """

    # 1. Missing / empty
    if not raw_gstin or not raw_gstin.strip():
        return GSTINCheckResult(
            status="warning",
            score_or_signal="missing_gstin",
            evidence="No GSTIN was provided in the request.",
            details={
                "normalized": None,
                "format_valid": None,
                "checksum_valid": None,
                "registry_lookup": "NOT_IMPLEMENTED",
            },
        )

    normalized = _normalize(raw_gstin)

    # 2. Format validation
    if not GSTIN_REGEX.match(normalized):
        return GSTINCheckResult(
            status="fail",
            score_or_signal="invalid_format",
            evidence=(
                f"GSTIN '{raw_gstin}' (normalized: '{normalized}') does not match "
                "the official 15-character GSTIN format "
                "(2-digit state + 10-char PAN + entity + Z + check digit)."
            ),
            details={
                "normalized": normalized,
                "length": len(normalized),
                "format_valid": False,
                "checksum_valid": None,
                "registry_lookup": "NOT_IMPLEMENTED",
            },
        )

    state_code = normalized[:2]
    pan_portion = normalized[2:12]
    check_char = normalized[14]

    # 3. State code plausibility
    state_valid = state_code in VALID_STATE_CODES

    # 4. Checksum validation
    expected_check = _compute_check_digit(normalized[:14])
    checksum_valid = check_char == expected_check

    if not checksum_valid:
        return GSTINCheckResult(
            status="fail",
            score_or_signal="invalid_checksum",
            evidence=(
                f"GSTIN '{normalized}' has an invalid check digit. "
                f"Expected '{expected_check}', found '{check_char}'. "
                "This GSTIN fails the official GSTN Luhn mod-36 checksum."
            ),
            details={
                "normalized": normalized,
                "format_valid": True,
                "checksum_valid": False,
                "state_code": state_code,
                "state_code_known": state_valid,
                "pan_portion": pan_portion,
                "provided_check_digit": check_char,
                "expected_check_digit": expected_check,
                "registry_lookup": "NOT_IMPLEMENTED",
            },
        )

    # 5. All offline checks pass
    return GSTINCheckResult(
        status="pass",
        score_or_signal="valid_checksum",
        evidence=(
            f"GSTIN '{normalized}' passes format validation and the GSTN "
            "Luhn mod-36 checksum. "
            "Note: registry verification against the live GST portal is NOT "
            "implemented in this version — format/checksum validity does not "
            "confirm the company's existence or active registration."
        ),
        details={
            "normalized": normalized,
            "format_valid": True,
            "checksum_valid": True,
            "state_code": state_code,
            "state_code_known": state_valid,
            "pan_portion": pan_portion,
            "check_digit": check_char,
            "registry_lookup": "NOT_IMPLEMENTED",
        },
    )
