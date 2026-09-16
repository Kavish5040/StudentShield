#!/usr/bin/env python3
"""
scripts/process_emscad.py

Reproducible preprocessing pipeline for the Employment Scam Aegean Dataset (EMSCAD).
Converts raw immutable data from data/raw/emscad/fake_job_postings.csv into
StudentShield-compatible schema format under data/processed/emscad/.

Governance Compliance:
- Input data is read-only and immutable.
- Explicit label normalization: 1 -> 'scam', 0 -> 'legitimate'.
- Exact duplicate detection and exclusion based on content features.
- Template-aware leakage prevention: Grouped splitting on company/description hashes.
- Standardized entity tokens ([URL], [EMAIL], [PHONE]) for anonymized hashes.
- Complete metadata logging with input/output SHA-256 hashes and distributions.
"""

import os
import sys
import csv
import json
import re
import hashlib
import random
from datetime import datetime, timezone
from collections import defaultdict, Counter

EXPECTED_RAW_SHA256 = "59253295129d8b6a27607f9904f7d4ddf4dbb0ee35e079c7eb51b58b5e62bf60"
EXPECTED_RAW_ROWS = 17880
EXPECTED_RAW_COLS = 18

URL_TOKEN_RE = re.compile(r'#URL_[a-f0-9]{64}')
EMAIL_TOKEN_RE = re.compile(r'#EMAIL_[a-f0-9]{64}')
PHONE_TOKEN_RE = re.compile(r'#PHONE_[a-f0-9]{64}')
GREEK_CHAR_RE = re.compile(r'[\u0370-\u03FF]')


def compute_sha256(filepath: str) -> str:
    """Compute SHA-256 checksum of a file."""
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def normalize_text_tokens(text: str) -> str:
    """Replace anonymized hex tokens with standardized entity tokens."""
    if not text:
        return ""
    text = URL_TOKEN_RE.sub('[URL]', text)
    text = EMAIL_TOKEN_RE.sub('[EMAIL]', text)
    text = PHONE_TOKEN_RE.sub('[PHONE]', text)
    return text.strip()


def build_composite_text(row: dict) -> str:
    """
    Construct standardized StudentShield text representation by assembling
    available textual sections with descriptive header tags.
    """
    parts = []
    
    title = normalize_text_tokens(row.get('title', ''))
    if title:
        parts.append(f"Title: {title}")
        
    company_profile = normalize_text_tokens(row.get('company_profile', ''))
    if company_profile:
        parts.append(f"Company Profile: {company_profile}")
        
    description = normalize_text_tokens(row.get('description', ''))
    if description:
        parts.append(f"Job Description: {description}")
        
    requirements = normalize_text_tokens(row.get('requirements', ''))
    if requirements:
        parts.append(f"Requirements: {requirements}")
        
    benefits = normalize_text_tokens(row.get('benefits', ''))
    if benefits:
        parts.append(f"Benefits: {benefits}")
        
    return "\n\n".join(parts)


def parse_country(location: str) -> str:
    """Extract 2-letter ISO country code from location string if present."""
    if not location:
        return ""
    parts = [p.strip() for p in location.split(',')]
    if parts and len(parts[0]) == 2 and parts[0].isalpha() and parts[0].isupper():
        return parts[0]
    return ""


def detect_language(text: str) -> str:
    """Heuristic language detection for EMSCAD (English default, Greek detection)."""
    if GREEK_CHAR_RE.search(text):
        return "el"
    return "en"


def extract_risk_signals(row: dict, raw_text: str) -> dict:
    """Extract structured heuristic risk signals from listing metadata."""
    return {
        "has_company_logo": int(row.get('has_company_logo', '0') == '1'),
        "has_questions": int(row.get('has_questions', '0') == '1'),
        "telecommuting": int(row.get('telecommuting', '0') == '1'),
        "has_company_profile": bool(row.get('company_profile', '').strip()),
        "has_salary_range": bool(row.get('salary_range', '').strip()),
        "has_requirements": bool(row.get('requirements', '').strip()),
        "has_benefits": bool(row.get('benefits', '').strip()),
        "url_token_count": len(URL_TOKEN_RE.findall(raw_text)),
        "email_token_count": len(EMAIL_TOKEN_RE.findall(raw_text)),
        "phone_token_count": len(PHONE_TOKEN_RE.findall(raw_text)),
    }


def main():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    raw_path = os.path.join(base_dir, "data", "raw", "emscad", "fake_job_postings.csv")
    out_dir = os.path.join(base_dir, "data", "processed", "emscad")
    os.makedirs(out_dir, exist_ok=True)

    print("=== StudentShield EMSCAD Preprocessing Pipeline ===")
    print(f"Start Time: {datetime.now(timezone.utc).isoformat()}")
    print(f"Raw Input: {raw_path}")

    # 1. Validate Input File Integrity
    if not os.path.exists(raw_path):
        print(f"ERROR: Raw input file not found: {raw_path}", file=sys.stderr)
        sys.exit(1)

    raw_sha256 = compute_sha256(raw_path)
    print(f"Raw SHA-256: {raw_sha256}")
    if raw_sha256 != EXPECTED_RAW_SHA256:
        print(f"ERROR: Raw file SHA-256 mismatch! Expected {EXPECTED_RAW_SHA256}, got {raw_sha256}", file=sys.stderr)
        sys.exit(1)

    # 2. Read and Validate Structure
    raw_rows = []
    parsing_errors = 0
    with open(raw_path, 'r', encoding='utf-8', errors='replace') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        if len(fieldnames) != EXPECTED_RAW_COLS:
            print(f"ERROR: Expected {EXPECTED_RAW_COLS} columns, found {len(fieldnames)}", file=sys.stderr)
            sys.exit(1)
        for idx, row in enumerate(reader, start=1):
            if len(row) != EXPECTED_RAW_COLS:
                parsing_errors += 1
            raw_rows.append(row)

    print(f"Read {len(raw_rows)} rows (Parsing errors: {parsing_errors})")
    if len(raw_rows) != EXPECTED_RAW_ROWS:
        print(f"ERROR: Expected {EXPECTED_RAW_ROWS} rows, read {len(raw_rows)}", file=sys.stderr)
        sys.exit(1)

    # 3. Label Validation
    raw_label_counts = Counter(r['fraudulent'] for r in raw_rows)
    print(f"Raw label distribution: {dict(raw_label_counts)}")
    if set(raw_label_counts.keys()) != {'0', '1'}:
        print(f"ERROR: Unexpected label values in raw data: {raw_label_counts.keys()}", file=sys.stderr)
        sys.exit(1)

    # 4. Content Deduplication (Excluding job_id)
    seen_content = {}
    deduplicated_rows = []
    duplicate_records = []

    content_fields = [k for k in fieldnames if k != 'job_id']
    for r in raw_rows:
        content_key = tuple(r[k] for k in content_fields)
        if content_key in seen_content:
            duplicate_records.append({
                "duplicate_job_id": r['job_id'],
                "original_job_id": seen_content[content_key]['job_id'],
                "title": r['title'],
                "label": r['fraudulent']
            })
        else:
            seen_content[content_key] = r
            deduplicated_rows.append(r)

    print(f"Deduplication: {len(duplicate_records)} exact duplicates identified and removed.")
    print(f"Retained unique records: {len(deduplicated_rows)}")

    # 5. Leakage-Aware Template Grouping
    # Group records by company_profile hash if present, else description hash, else unique job_id
    groups = defaultdict(list)
    for r in deduplicated_rows:
        cp = r.get('company_profile', '').strip()
        desc = r.get('description', '').strip()
        if cp:
            gkey = 'cp_' + hashlib.md5(cp.encode('utf-8')).hexdigest()
        elif desc:
            gkey = 'desc_' + hashlib.md5(desc.encode('utf-8')).hexdigest()
        else:
            gkey = 'id_' + r['job_id']
        groups[gkey].append(r)

    print(f"Formed {len(groups)} distinct template/narrative groups.")

    # 6. Stratified Group Partitioning (70% Train, 15% Val, 15% Test)
    # Seed 42 for deterministic reproducibility
    random.seed(42)
    scam_groups = sorted([g for g, rlist in groups.items() if rlist[0]['fraudulent'] == '1'])
    real_groups = sorted([g for g, rlist in groups.items() if rlist[0]['fraudulent'] == '0'])

    random.shuffle(scam_groups)
    random.shuffle(real_groups)

    def partition_groups(group_list):
        n = len(group_list)
        n_train = int(n * 0.70)
        n_val = int(n * 0.15)
        return (
            set(group_list[:n_train]),
            set(group_list[n_train:n_train + n_val]),
            set(group_list[n_train + n_val:])
        )

    train_sg, val_sg, test_sg = partition_groups(scam_groups)
    train_rg, val_rg, test_rg = partition_groups(real_groups)

    train_groups = train_sg | train_rg
    val_groups = val_sg | val_rg
    test_groups = test_sg | test_rg

    group_split_assignment = {}
    for g in train_groups:
        group_split_assignment[g] = "train"
    for g in val_groups:
        group_split_assignment[g] = "validation"
    for g in test_groups:
        group_split_assignment[g] = "test"

    # 7. Transform to StudentShield Unified Schema
    processed_records = []
    split_counts = {
        "train": {"total": 0, "legitimate": 0, "scam": 0},
        "validation": {"total": 0, "legitimate": 0, "scam": 0},
        "test": {"total": 0, "legitimate": 0, "scam": 0}
    }

    for gkey, rlist in groups.items():
        split_name = group_split_assignment[gkey]
        for r in rlist:
            raw_text_concat = " ".join([
                r.get('title', ''),
                r.get('company_profile', ''),
                r.get('description', ''),
                r.get('requirements', ''),
                r.get('benefits', '')
            ])
            
            assembled_text = build_composite_text(r)
            norm_label = "scam" if r['fraudulent'] == '1' else "legitimate"
            country_val = parse_country(r.get('location', ''))
            lang_val = detect_language(assembled_text)
            risk_signals = extract_risk_signals(r, raw_text_concat)

            split_counts[split_name]["total"] += 1
            split_counts[split_name][norm_label] += 1

            record = {
                # StudentShield Core Schema (17 fields)
                "id": f"emscad_{r['job_id']}",
                "text": assembled_text,
                "company": "",  # Not provided in raw EMSCAD
                "email": "",    # Anonymized in raw EMSCAD
                "website": "",  # Anonymized in raw EMSCAD
                "phone": "",    # Anonymized in raw EMSCAD
                "upi": "",      # Non-existent in EMSCAD collection timeframe
                "fee_requested": "",  # Not reliably provided
                "label": norm_label,
                "reason": "EMSCAD ground-truth annotation (Vidros et al., 2017)",
                "source": "emscad",
                "source_id": str(r['job_id']),
                "data_type": "real",
                "original_label": str(r['fraudulent']),
                "risk_signals": json.dumps(risk_signals),
                "language": lang_val,
                "country": country_val,
                "split": split_name,

                # Preserved Structured Attributes
                "job_id": r['job_id'],
                "title": r.get('title', ''),
                "location": r.get('location', ''),
                "department": r.get('department', ''),
                "salary_range": r.get('salary_range', ''),
                "employment_type": r.get('employment_type', ''),
                "required_experience": r.get('required_experience', ''),
                "required_education": r.get('required_education', ''),
                "industry": r.get('industry', ''),
                "function": r.get('function', ''),
                "telecommuting": r.get('telecommuting', ''),
                "has_company_logo": r.get('has_company_logo', ''),
                "has_questions": r.get('has_questions', '')
            }
            processed_records.append(record)

    # Sort deterministically by integer job_id
    processed_records.sort(key=lambda x: int(x['job_id']))

    # 8. Write Output Files
    field_order = list(processed_records[0].keys())

    # Full processed dataset
    full_csv_path = os.path.join(out_dir, "emscad_processed.csv")
    with open(full_csv_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=field_order)
        writer.writeheader()
        writer.writerows(processed_records)

    # Split-specific partitions
    for sp in ["train", "validation", "test"]:
        sp_rows = [r for r in processed_records if r['split'] == sp]
        sp_csv_path = os.path.join(out_dir, f"{sp}.csv")
        with open(sp_csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=field_order)
            writer.writeheader()
            writer.writerows(sp_rows)

    # 9. Write Processing Metadata
    output_sha256 = compute_sha256(full_csv_path)
    metadata = {
        "pipeline_name": "process_emscad.py",
        "pipeline_version": "1.0.0",
        "processing_timestamp": datetime.now(timezone.utc).isoformat(),
        "input": {
            "file": "data/raw/emscad/fake_job_postings.csv",
            "sha256": raw_sha256,
            "row_count": len(raw_rows),
            "column_count": len(fieldnames),
            "label_distribution": dict(raw_label_counts)
        },
        "deduplication": {
            "method": "Exact match on all content fields excluding job_id",
            "duplicates_removed": len(duplicate_records),
            "retained_records": len(deduplicated_rows)
        },
        "leakage_prevention": {
            "grouping_strategy": "Company profile hash when present, else description hash, else job_id",
            "total_groups": len(groups),
            "scam_groups": len(scam_groups),
            "real_groups": len(real_groups),
            "split_ratio": "70% Train, 15% Validation, 15% Test",
            "seed": 42
        },
        "output": {
            "file": "data/processed/emscad/emscad_processed.csv",
            "sha256": output_sha256,
            "row_count": len(processed_records),
            "column_count": len(field_order),
            "columns": field_order,
            "label_distribution": {
                "legitimate": sum(1 for r in processed_records if r['label'] == 'legitimate'),
                "scam": sum(1 for r in processed_records if r['label'] == 'scam')
            },
            "split_partitions": split_counts
        },
        "transformations": [
            "Validated raw CSV row count (17,880), column count (18), and SHA-256.",
            "Dropped 281 exact content duplicate rows, preserving first occurrence.",
            "Normalized labels: 0 -> 'legitimate', 1 -> 'scam'.",
            "Standardized anonymization tokens: #URL_<hash> -> [URL], #EMAIL_<hash> -> [EMAIL], #PHONE_<hash> -> [PHONE].",
            "Constructed composite tagged text block from title, company_profile, description, requirements, benefits.",
            "Derived country from location prefix and language from text heuristics.",
            "Synthesized risk_signals JSON containing company logo, questions, telecommuting, and token frequencies.",
            "Executed leakage-aware group-stratified train/validation/test partitioning."
        ]
    }

    meta_path = os.path.join(out_dir, "processing_metadata.json")
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2)

    print(f"\nProcessing Complete!")
    print(f"Output written to: {out_dir}")
    print(f"Full CSV SHA-256: {output_sha256}")
    print(f"Processed Rows: {len(processed_records)}")
    print(f"Split distribution:")
    for sp, cnts in split_counts.items():
        print(f"  {sp}: total={cnts['total']}, legitimate={cnts['legitimate']}, scam={cnts['scam']}")


if __name__ == '__main__':
    main()
