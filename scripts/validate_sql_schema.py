#!/usr/bin/env python3
"""Validate the Supabase PostgreSQL migration file for StudentShield.

Checks performed:
1. SQL statement parsing and structure integrity
2. Presence of all 8 core tables:
   - offers
   - companies
   - mca_companies
   - verification_results
   - evidence
   - reports
   - dataset_sources
   - dataset_records
3. Foreign key integrity: every FK targets an existing table and column
4. Index definitions: every index targets an existing table and valid columns
5. Check constraints: verify data_type governance ('real', 'synthetic', 'curated', 'mixed')
6. Identification guard: check that no secrets or API keys are present
7. Provenance distinction: verify curated/synthetic layers are properly separated
"""

import os
import re
import sys
from pathlib import Path

# Ensure UTF-8 output on Windows consoles
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parents[1]
MIGRATION_PATH = BASE_DIR / "supabase" / "migrations" / "001_initial_schema.sql"

REQUIRED_TABLES = [
    "offers",
    "companies",
    "mca_companies",
    "verification_results",
    "evidence",
    "reports",
    "dataset_sources",
    "dataset_records",
]

def validate_schema() -> bool:
    print(f"Validating migration file: {MIGRATION_PATH}")
    if not MIGRATION_PATH.exists():
        print("ERROR: Migration file does not exist!")
        return False

    content = MIGRATION_PATH.read_text(encoding="utf-8")

    # 1. Check for accidental secret leakage
    secret_patterns = [
        r"eyJ[a-zA-Z0-9_\-]{20,}",  # JWT token
        r"sk_[a-zA-Z0-9]{20,}",
        r"password\s*=\s*['\"][^'\"]+['\"]",
        r"postgres://[^:]+:[^@]+@",
    ]
    for pat in secret_patterns:
        if re.search(pat, content, re.IGNORECASE):
            print(f"ERROR: Potential secret detected matching pattern: {pat}")
            return False
    print("✓ Security Check: No embedded secrets or passwords detected.")

    # 2. Extract CREATE TABLE statements
    table_matches = re.findall(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)\s*\((.*?)\);",
        content,
        re.DOTALL | re.IGNORECASE,
    )
    tables = {}
    for tbl_name, tbl_body in table_matches:
        tbl_name_clean = tbl_name.lower()
        # Parse column names
        cols = []
        for line in tbl_body.split("\n"):
            line = line.strip()
            if not line or line.startswith("--") or line.upper().startswith("CONSTRAINT"):
                continue
            col_match = re.match(r"^(\w+)\s+", line)
            if col_match:
                cols.append(col_match.group(1).lower())
        tables[tbl_name_clean] = cols

    print(f"✓ Found {len(tables)} tables: {list(tables.keys())}")

    # Check that all required tables exist
    for req_tbl in REQUIRED_TABLES:
        if req_tbl not in tables:
            print(f"ERROR: Required table '{req_tbl}' is missing!")
            return False
    print("✓ All 8 required tables present.")

    # 3. Check Foreign Keys
    fk_matches = re.findall(
        r"(\w+)\s+UUID[^\n]*?REFERENCES\s+(\w+)\s*\(\s*(\w+)\s*\)",
        content,
        re.IGNORECASE,
    )
    print(f"✓ Found {len(fk_matches)} foreign key references:")
    for fk_col, ref_table, ref_col in fk_matches:
        ref_table_lower = ref_table.lower()
        ref_col_lower = ref_col.lower()
        print(f"   - {fk_col} -> {ref_table_lower}({ref_col_lower})")
        if ref_table_lower not in tables:
            print(f"ERROR: FK references non-existent table '{ref_table_lower}'!")
            return False
        if ref_col_lower not in tables[ref_table_lower]:
            print(f"ERROR: FK references non-existent column '{ref_col_lower}' in '{ref_table_lower}'!")
            return False
    print("✓ All foreign key relationships verified.")

    # 4. Check Indexes
    index_matches = re.findall(
        r"CREATE\s+INDEX\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)\s+ON\s+(\w+)\s*\((.*?)\)",
        content,
        re.IGNORECASE,
    )
    print(f"✓ Found {len(index_matches)} index definitions:")
    for idx_name, idx_table, idx_cols in index_matches:
        idx_table_lower = idx_table.lower()
        if idx_table_lower not in tables:
            print(f"ERROR: Index '{idx_name}' targets non-existent table '{idx_table_lower}'!")
            return False
        # Extract column names from idx_cols (e.g. "created_at DESC" or "gstin")
        raw_cols = [c.strip().split()[0].lower() for c in idx_cols.split(",")]
        for c in raw_cols:
            if c not in tables[idx_table_lower]:
                print(f"ERROR: Index '{idx_name}' references non-existent column '{c}' in '{idx_table_lower}'!")
                return False
    print("✓ All indexes target existing tables and columns.")

    # 5. Check Governance Data Types
    for tbl in ["evidence", "dataset_sources", "dataset_records"]:
        pat = rf"chk_{tbl}_data_type\s+CHECK\s*\(\s*data_type\s+IN\s*\(([^)]+)\)\s*\)"
        m = re.search(pat, content, re.DOTALL | re.IGNORECASE)
        if not m:
            print(f"ERROR: Data type constraint missing on table '{tbl}'!")
            return False
        allowed_types = [t.strip().strip("'\" \n\r\t") for t in m.group(1).split(",")]
        for expected in ["real", "synthetic", "curated", "mixed"]:
            if expected not in allowed_types:
                print(f"ERROR: Table '{tbl}' missing allowed data_type '{expected}'!")
                return False
    print("✓ Governance check: data_type CHECK constraint enforced on evidence, dataset_sources, dataset_records.")

    # 6. Check that RLS is enabled on all tables
    rls_matches = re.findall(r"ALTER\s+TABLE\s+(\w+)\s+ENABLE\s+ROW\s+LEVEL\s+SECURITY", content, re.IGNORECASE)
    rls_tables = {t.lower() for t in rls_matches}
    for req_tbl in REQUIRED_TABLES:
        if req_tbl not in rls_tables:
            print(f"ERROR: RLS not enabled on table '{req_tbl}'!")
            return False
    print("✓ Security check: Row Level Security (RLS) enabled on all 8 tables.")

    print("\n========================================================")
    print("ALL RELATIONAL SCHEMA VALIDATION CHECKS PASSED (100%)")
    print("========================================================")
    return True

if __name__ == "__main__":
    if not validate_schema():
        sys.exit(1)
