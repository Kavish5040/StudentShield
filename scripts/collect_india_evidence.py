#!/usr/bin/env python3
"""Collect and audit curated Indian recruitment scam evidence.

This script fetches ONLY the 4 verified sources listed in `docs/INDIA_EVIDENCE_ACQUISITION_AUDIT.md`:
1. I4C: Rise in "Fake CAPTCHA Filling Jobs" based cybercrime (2025-04-08)
2. I4C: Fraudsters sending Fake Job Offer SMSs to perpetrate Cybercrime (2022-08-29)
3. PIB: Postal Department issues advisory warning about Fake job rackets (2023-10-21)
4. AAI: Beware of the fraudulent job offers in the name of AAI (2023-11-13)

Unverified sources (Ministry of Labour, MEA) are excluded and not fabricated.
This constitutes a CURATED PUBLIC EVIDENCE layer, not a real incident dataset.
Every record carries data_type = "curated", country = "IN", and does not fabricate
case-level identifiers.

Dependencies:
- requests>=2.31.0
- beautifulsoup4>=4.12.2
- pdfminer.six>=20221105
"""

import argparse
import datetime
import hashlib
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional

import requests
from bs4 import BeautifulSoup
from pdfminer.high_level import extract_text

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "data" / "raw" / "india_evidence"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

JSONL_OUTPUT_FILE = OUTPUT_DIR / "india_evidence.jsonl"
METADATA_OUTPUT_FILE = OUTPUT_DIR / "india_evidence_metadata.json"

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# ---------------------------------------------------------------------------
# Verified Sources Specification
# ---------------------------------------------------------------------------

SOURCES_SPEC = [
    {
        "source_id": "I4C-TAU-ADV-004-2025",
        "record_id": "in_curated_i4c_001",
        "source": "i4c",
        "agency": "Indian Cyber Crime Coordination Centre (I4C)",
        "title": "Rise in “Fake CAPTCHA Filling Jobs” based cybercrime",
        "date": "2025-04-08",
        "url": "https://cybercrime.gov.in/Webform/theme/resources/advisories/ADVISORY%20TAU-ADV-004_Captcha%20Filling%20Fraud_08.04.2025.pdf",
        "local_filename": "i4c_captcha_filling_fraud_advisory_20250408.pdf",
        "doc_type": "pdf",
        "original_label": "Rise in “Fake CAPTCHA Filling Jobs” based cybercrime",
        "label": "suspicious",
        "fee_requested": "yes",
        "reason": (
            "Official I4C advisory warning against fraudulent CAPTCHA-filling job schemes "
            "promoted on social media and messaging platforms promising high earnings for minimal effort, "
            "demanding upfront registration/training fees or software charges, using fabricated agreements, "
            "and withholding withdrawals while demanding additional fees."
        ),
        "risk_signals": [
            "upfront_fee_requested",
            "unrealistic_earnings",
            "task_fraud",
            "fee_for_training_software",
            "denied_withdrawals",
            "fabricated_agreements"
        ],
        "language": "en",
        "country": "IN",
    },
    {
        "source_id": "I4C-CYBER-160-2022",
        "record_id": "in_curated_i4c_002",
        "source": "i4c",
        "agency": "Indian Cyber Crime Coordination Centre (I4C)",
        "title": "Fraudsters sending Fake Job Offer SMSs to perpetrate Cybercrime",
        "date": "2022-08-29",
        "url": "https://cybercrime.gov.in/Webform/theme/resources/advisories/FraudsterssendingFakeJobOfferSMSstoperpetrateCybercrime.pdf",
        "local_filename": "i4c_fake_job_sms_advisory_20220829.pdf",
        "doc_type": "pdf",
        "original_label": "Fraudsters sending Fake Job Offer SMSs to perpetrate Cybercrime",
        "label": "suspicious",
        "fee_requested": "yes",
        "reason": (
            "Official I4C advisory warning that cyber fraudsters send unsolicited Fake Job Offer SMSs "
            "promising high daily salaries with wa.me WhatsApp redirect links, directing victims to "
            "malicious registration websites to siphon sensitive personal data and demanding advance "
            "money for verification and registration."
        ),
        "risk_signals": [
            "unsolicited_sms_offer",
            "whatsapp_redirection",
            "malicious_link",
            "advance_fee_requested",
            "personal_data_theft",
            "unrealistic_daily_salary",
            "urgency"
        ],
        "language": "en",
        "country": "IN",
    },
    {
        "source_id": "PIB-POST-1969732-2023",
        "record_id": "in_curated_pib_001",
        "source": "pib",
        "agency": "Press Information Bureau (PIB) – India Post / Department of Posts",
        "title": "Postal Department issues advisory warning about Fake job rackets",
        "date": "2023-10-21",
        "url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=1969732&lang=2&reg=48",
        "local_filename": "pib_india_post_fake_job_rackets_1969732.html",
        "doc_type": "pib_html",
        "original_label": "Postal Department issues advisory warning about Fake job rackets / Fake selection orders",
        "label": "suspicious",
        "fee_requested": "yes",
        "reason": (
            "Official Department of Posts advisory warning that fraudulent individuals are issuing fake selection "
            "orders and offer letters online and on social media using the unauthorized trademark, name, and logo "
            "of India Post with duplicitous signatures, soliciting pre-employment fees from prospective job applicants."
        ),
        "risk_signals": [
            "impersonation_government_agency",
            "fake_selection_order",
            "unauthorized_logo_usage",
            "pre_employment_fee_solicitation",
            "fraudulent_offer_letter"
        ],
        "language": "en",
        "country": "IN",
    },
    {
        "source_id": "AAI-PR-25-2023",
        "record_id": "in_curated_aai_001",
        "source": "aai",
        "agency": "Airports Authority of India (AAI)",
        "title": "Beware of the fraudulent job offers in the name of AAI",
        "date": "2023-11-13",
        "url": "https://www.aai.aero/sites/default/files/press_release_news/Press-%20fraudulent%20job%20offers.pdf",
        "secondary_url": "https://www.aai.aero/en/node/388945",
        "local_filename": "aai_fraudulent_job_offers_press_release_20231113.pdf",
        "secondary_filename": "aai_node_388945_landing_page.html",
        "doc_type": "pdf_with_page",
        "original_label": "Beware of the fraudulent job offers in the name of AAI",
        "label": "suspicious",
        "fee_requested": "yes",
        "reason": (
            "Official Airports Authority of India press release warning against widespread recruitment misinformation "
            "and fraudulent job offers circulating on email and social media promising jobs in exchange for payment, "
            "and soliciting sensitive personal/financial information and unauthorized fees."
        ),
        "risk_signals": [
            "impersonation_public_sector",
            "promising_jobs_for_payment",
            "social_media_misinformation",
            "sensitive_financial_info_requested",
            "fake_recruitment_advertisement"
        ],
        "language": "en",
        "country": "IN",
    },
]

# ---------------------------------------------------------------------------
# Utility Functions
# ---------------------------------------------------------------------------

def calculate_sha256(filepath: Path) -> str:
    """Compute the SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with filepath.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def download_file(url: str, dest_path: Path, timeout: int = 30) -> Dict[str, Any]:
    """Download a file with standard HTTPS verification, returning download metadata."""
    headers = {"User-Agent": USER_AGENT}
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        dest_path.write_bytes(resp.content)
        file_size = dest_path.stat().st_size
        sha256 = calculate_sha256(dest_path)
        content_type = resp.headers.get("Content-Type", "")
        return {
            "status": "success",
            "http_status": resp.status_code,
            "content_type": content_type,
            "file_size": file_size,
            "sha256": sha256,
            "error": None
        }
    except requests.exceptions.SSLError as ssl_err:
        logging.error("SSL verification error downloading %s: %s", url, ssl_err)
        return {
            "status": "ssl_error",
            "http_status": None,
            "content_type": None,
            "file_size": None,
            "sha256": None,
            "error": f"SSLError: {str(ssl_err)}"
        }
    except Exception as exc:
        logging.error("Failed to download %s: %s", url, exc)
        return {
            "status": "error",
            "http_status": getattr(getattr(exc, "response", None), "status_code", None),
            "content_type": None,
            "file_size": None,
            "sha256": None,
            "error": f"{type(exc).__name__}: {str(exc)}"
        }


def clean_text(raw_text: str) -> str:
    """Clean and normalize extracted text."""
    # Replace form feed and non-breaking space
    text = raw_text.replace("\x0c", "\n").replace("\u00a0", " ")
    # Normalize Windows CRLF
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Collapse 3+ newlines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Normalize multiple inline spaces
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    text = "\n".join(lines).strip()
    return text


def extract_text_from_pdf(filepath: Path) -> str:
    """Extract and normalize text from a local PDF using pdfminer.six."""
    raw = extract_text(str(filepath))
    return clean_text(raw)


def extract_text_from_pib_html(filepath: Path) -> str:
    """Extract article text from a local PIB HTML press release using BeautifulSoup."""
    html = filepath.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(html, "html.parser")
    
    # Target the specific PIB press release container
    main_div = soup.find("div", class_="innner-page-main-about-us-content-right-part")
    if not main_div:
        main_div = soup.find("div", class_="ReleaseContent") or soup.find("body")
    
    if not main_div:
        return ""
    
    # Remove script and style elements
    for s in main_div(["script", "style"]):
        s.decompose()
        
    text = main_div.get_text(separator="\n", strip=True)
    return clean_text(text)

# ---------------------------------------------------------------------------
# Ingestion & Audit Pipeline
# ---------------------------------------------------------------------------

def collect_evidence(download_fresh: bool = True) -> Dict[str, Any]:
    """Execute the full acquisition, text extraction, and metadata recording."""
    audit_summary = {
        "generated_timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source_count_attempted": len(SOURCES_SPEC),
        "source_count_downloaded": 0,
        "source_count_failed": 0,
        "records_created": 0,
        "sources": [],
        "errors_and_warnings": []
    }

    records: List[Dict[str, Any]] = []

    for spec in SOURCES_SPEC:
        source_meta = {
            "source_id": spec["source_id"],
            "agency": spec["agency"],
            "title": spec["title"],
            "date": spec["date"],
            "url": spec["url"],
            "local_filename": spec["local_filename"],
            "http_status": None,
            "content_type": None,
            "file_size_bytes": None,
            "sha256": None,
            "extraction_status": "pending",
            "records_count": 0,
            "errors": []
        }

        dest_file = OUTPUT_DIR / spec["local_filename"]
        
        # Download primary source file
        if download_fresh or not dest_file.exists():
            logging.info("Downloading primary file for %s from %s", spec["source_id"], spec["url"])
            dl_res = download_file(spec["url"], dest_file)
        else:
            logging.info("Reusing existing file %s for %s", dest_file, spec["source_id"])
            dl_res = {
                "status": "success",
                "http_status": 200,
                "content_type": "cached",
                "file_size": dest_file.stat().st_size,
                "sha256": calculate_sha256(dest_file),
                "error": None
            }

        source_meta["http_status"] = dl_res.get("http_status")
        source_meta["content_type"] = dl_res.get("content_type")
        source_meta["file_size_bytes"] = dl_res.get("file_size")
        source_meta["sha256"] = dl_res.get("sha256")

        if dl_res["status"] != "success":
            err_msg = f"Failed to acquire {spec['source_id']} ({spec['url']}): {dl_res.get('error')}"
            logging.error(err_msg)
            source_meta["extraction_status"] = "failed"
            source_meta["errors"].append(err_msg)
            audit_summary["errors_and_warnings"].append(err_msg)
            audit_summary["source_count_failed"] += 1
            audit_summary["sources"].append(source_meta)
            continue

        # Download secondary file if present (e.g. AAI landing page)
        if "secondary_url" in spec and "secondary_filename" in spec:
            sec_dest = OUTPUT_DIR / spec["secondary_filename"]
            if download_fresh or not sec_dest.exists():
                logging.info("Downloading secondary landing page for %s: %s", spec["source_id"], spec["secondary_url"])
                sec_dl = download_file(spec["secondary_url"], sec_dest)
                source_meta["secondary_page"] = {
                    "url": spec["secondary_url"],
                    "filename": spec["secondary_filename"],
                    "sha256": sec_dl.get("sha256"),
                    "http_status": sec_dl.get("http_status"),
                    "file_size": sec_dl.get("file_size")
                }

        audit_summary["source_count_downloaded"] += 1

        # Extract text based on doc_type
        extracted_text = ""
        try:
            if spec["doc_type"] in ("pdf", "pdf_with_page"):
                extracted_text = extract_text_from_pdf(dest_file)
            elif spec["doc_type"] == "pib_html":
                extracted_text = extract_text_from_pib_html(dest_file)
            else:
                raise ValueError(f"Unknown doc_type: {spec['doc_type']}")

            if not extracted_text:
                raise ValueError("Extracted text is empty")

            source_meta["extraction_status"] = "success"
            source_meta["extracted_text_char_count"] = len(extracted_text)
        except Exception as exc:
            err_msg = f"Text extraction error for {spec['source_id']}: {type(exc).__name__} - {str(exc)}"
            logging.error(err_msg)
            source_meta["extraction_status"] = "extraction_error"
            source_meta["errors"].append(err_msg)
            audit_summary["errors_and_warnings"].append(err_msg)
            audit_summary["sources"].append(source_meta)
            continue

        # Build Common Schema Record (17 standard fields)
        record = {
            "id": spec["record_id"],
            "text": extracted_text,
            "company": "",  # Empty: advisories describe generic patterns, no fabricated entities
            "email": "",    # Empty: no individual scammer email fabricated
            "website": "",  # Empty: no individual scammer site fabricated
            "phone": "",    # Empty: no individual victim/scammer phone fabricated
            "upi": "",      # Empty: no individual UPI ID fabricated
            "fee_requested": spec["fee_requested"],
            "label": spec["label"],
            "reason": spec["reason"],
            "source": spec["source"],
            "source_id": spec["source_id"],
            "data_type": "curated",
            "original_label": spec["original_label"],
            "risk_signals": spec["risk_signals"],
            "language": spec["language"],
            "country": spec["country"]
        }

        records.append(record)
        source_meta["records_count"] = 1
        audit_summary["sources"].append(source_meta)

    audit_summary["records_created"] = len(records)

    # Write out JSONL file
    with JSONL_OUTPUT_FILE.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    logging.info("Wrote %d records to %s", len(records), JSONL_OUTPUT_FILE)

    # Run deterministic validation
    val_report = validate_dataset(records, audit_summary)
    audit_summary["validation"] = val_report

    # Write out Metadata Audit file
    with METADATA_OUTPUT_FILE.open("w", encoding="utf-8") as f:
        json.dump(audit_summary, f, indent=2, ensure_ascii=False)
    logging.info("Wrote metadata audit to %s", METADATA_OUTPUT_FILE)

    return audit_summary

# ---------------------------------------------------------------------------
# Deterministic Validation
# ---------------------------------------------------------------------------

REQUIRED_FIELDS = [
    "id",
    "text",
    "company",
    "email",
    "website",
    "phone",
    "upi",
    "fee_requested",
    "label",
    "reason",
    "source",
    "source_id",
    "data_type",
    "original_label",
    "risk_signals",
    "language",
    "country"
]

def validate_dataset(records: List[Dict[str, Any]], audit_summary: Dict[str, Any]) -> Dict[str, Any]:
    """Run strict deterministic validation checks on generated records."""
    checks = {
        "valid_jsonl_structure": True,
        "required_fields_present": True,
        "data_type_is_curated": True,
        "country_is_in": True,
        "no_fabricated_identifiers": True,
        "no_duplicate_record_ids": True,
        "source_id_maps_to_verified_source": True,
        "text_non_empty": True,
        "all_checks_passed": False,
        "validation_errors": []
    }

    seen_ids = set()
    verified_source_ids = {s["source_id"] for s in SOURCES_SPEC}

    for idx, rec in enumerate(records):
        rec_id = rec.get("id")

        # Duplicate ID check
        if rec_id in seen_ids:
            checks["no_duplicate_record_ids"] = False
            checks["validation_errors"].append(f"Duplicate record ID: {rec_id}")
        seen_ids.add(rec_id)

        # Required fields
        missing = [f for f in REQUIRED_FIELDS if f not in rec]
        if missing:
            checks["required_fields_present"] = False
            checks["validation_errors"].append(f"Record {rec_id} missing fields: {missing}")

        # Data type check
        if rec.get("data_type") != "curated":
            checks["data_type_is_curated"] = False
            checks["validation_errors"].append(f"Record {rec_id} data_type is '{rec.get('data_type')}', expected 'curated'")

        # Country check
        if rec.get("country") != "IN":
            checks["country_is_in"] = False
            checks["validation_errors"].append(f"Record {rec_id} country is '{rec.get('country')}', expected 'IN'")

        # No fabricated identifiers check (company, email, website, phone, upi must be empty)
        for field in ["company", "email", "website", "phone", "upi"]:
            if rec.get(field) != "":
                checks["no_fabricated_identifiers"] = False
                checks["validation_errors"].append(f"Record {rec_id} has non-empty {field}: '{rec.get(field)}'")

        # Source ID maps to verified source
        if rec.get("source_id") not in verified_source_ids:
            checks["source_id_maps_to_verified_source"] = False
            checks["validation_errors"].append(f"Record {rec_id} unknown source_id '{rec.get('source_id')}'")

        # Text is non-empty
        if not rec.get("text") or len(rec.get("text").strip()) < 50:
            checks["text_non_empty"] = False
            checks["validation_errors"].append(f"Record {rec_id} text is empty or too short (< 50 chars)")

    # Overall pass
    checks["all_checks_passed"] = (
        len(checks["validation_errors"]) == 0 and
        len(records) == len(SOURCES_SPEC) and
        audit_summary["source_count_failed"] == 0
    )

    return checks

# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Acquire and validate curated India evidence.")
    parser.add_argument("--skip-download", action="store_true", help="Reuse existing files if present without re-downloading")
    args = parser.parse_args()

    logging.info("Starting India evidence acquisition pipeline...")
    result = collect_evidence(download_fresh=not args.skip_download)
    logging.info(
        "Finished: Attempted=%d, Downloaded=%d, Failed=%d, Records=%d, ValidationPassed=%s",
        result["source_count_attempted"],
        result["source_count_downloaded"],
        result["source_count_failed"],
        result["records_created"],
        result["validation"]["all_checks_passed"]
    )
    if not result["validation"]["all_checks_passed"]:
        logging.error("Validation failed with errors: %s", result["validation"]["validation_errors"])
        sys.exit(1)
