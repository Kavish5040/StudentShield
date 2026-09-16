# EMSCAD Processing Report

## 1. Input

- **Source File:** `data/raw/emscad/fake_job_postings.csv`
- **File Status:** Verified immutable and unmodified.
- **SHA-256 Checksum:** `59253295129d8b6a27607f9904f7d4ddf4dbb0ee35e079c7eb51b58b5e62bf60`
- **Raw Record Count:** 17,880 rows (plus 1 header row)
- **Raw Attribute Count:** 18 columns
- **Input Provenance:** Canonical EMSCAD mirror (Shivam Bansal / Kaggle), harvested from the University of the Aegean research corpus (Vidros et al., 2017).

---

## 2. Validation

The processing pipeline (`scripts/process_emscad.py`) verified the raw input against baseline integrity checks prior to ingestion:
- **Checksum Verification:** Input file matched the verified acquisition SHA-256 digest (`59253295129d8b6a27607f9904f7d4ddf4dbb0ee35e079c7eb51b58b5e62bf60`).
- **Row & Column Integrity:** Read exactly 17,880 data records across 18 columns with 0 parsing errors, 0 line-delimiter anomalies, and 0 column-count mismatches.
- **Label Invariance:** The target field `fraudulent` contained strictly values `'0'` and `'1'`, with zero missing or unexpected labels.
- **Raw Label Distribution:**
  - `0` (Legitimate): **17,014**
  - `1` (Fraudulent): **866**
  - Total: **17,880**

---

## 3. Schema Mapping

The raw schema was mapped into StudentShield's 17-attribute common schema, while preserving useful structured domain attributes:

| StudentShield Common Field | Ingested Source / Transformation | Observed Type / Value | Notes |
|---|---|---|---|
| `id` | Synthetic unique key: `f"emscad_{job_id}"` | String (e.g., `emscad_1`) | Deterministic primary key |
| `text` | Assembled multi-section tagged text | Text | Built from title, profile, description, requirements, benefits |
| `company` | *(Absent in EMSCAD)* | Empty / null (`""`) | Kept null to avoid synthetic hallucination |
| `email` | *(Anonymized in EMSCAD)* | Empty / null (`""`) | Original emails pre-hashed by researchers |
| `website` | *(Anonymized in EMSCAD)* | Empty / null (`""`) | Original URLs pre-hashed by researchers |
| `phone` | *(Anonymized in EMSCAD)* | Empty / null (`""`) | Original phones pre-hashed by researchers |
| `upi` | *(Non-existent in 2012–2014)* | Empty / null (`""`) | UPI was launched in 2016; unsupported |
| `fee_requested` | *(Not reliably provided)* | Empty / null (`""`) | Avoided guessing without verified evidence |
| `label` | Normalized target: `'0'` -> `'legitimate'`, `'1'` -> `'scam'` | String (`legitimate` / `scam`) | Primary binary ground truth |
| `reason` | Attribution constant | String | `"EMSCAD ground-truth annotation (Vidros et al., 2017)"` |
| `source` | Static identifier | String | `"emscad"` |
| `source_id` | Raw sequential identifier | String (`str(job_id)`) | Preserves original dataset index |
| `data_type` | Data provenance classification | String | `"real"` |
| `original_label` | Exact raw string value | String (`"0"` or `"1"`) | Audit trail preservation |
| `risk_signals` | Extracted metadata dictionary serialized as JSON | JSON string | Encodes `has_company_logo`, `has_questions`, `telecommuting`, token counts |
| `language` | Heuristic detection | String (`"en"` default, `"el"` if Greek script present) | Predominantly English |
| `country` | Extracted from `location` prefix | String (e.g., `"US"`, `"GB"`, `"IN"`) or empty | ISO 2-letter country code |
| `split` | Leakage-aware partition assignment | String (`"train"`, `"validation"`, `"test"`) | Partition label |

### Preserved Auxiliary Domain Attributes:
- `job_id`, `title`, `location`, `department`, `salary_range`, `employment_type`, `required_experience` (includes 381 internship listings), `required_education`, `industry`, `function`, `telecommuting`, `has_company_logo`, `has_questions`.

---

## 4. Label Normalization

- **Decision:** Mapped numeric binary labels to StudentShield canonical terms:
  - `0` -> `'legitimate'`
  - `1` -> `'scam'`
- **Observed Counts in Deduplicated Output:**
  - `legitimate`: **16,743** (95.14%)
  - `scam`: **856** (4.86%)
  - Total: **17,599**

---

## 5. Text Construction & Token Normalization

### 5.1 Tagged Multi-Section Assembly
To supply downstream NLP models with complete context while preserving structural boundaries, the textual columns were concatenated using explicit structural section tags:

```text
Title: <title>

Company Profile: <company_profile>

Job Description: <description>

Requirements: <requirements>

Benefits: <benefits>
```
*Missing or empty sections are cleanly omitted to avoid generating empty headers or literal null strings.*

### 5.2 Anonymization Token Normalization
The University of the Aegean researchers masked sensitive contact information in free-text fields using SHA-256 tokens (`#URL_<64-hex>`, `#EMAIL_<64-hex>`, `#PHONE_<64-hex>`). 
- **Processing Decision:** Standardized each hash pattern into clean semantic bracketed tokens:
  - `#URL_[a-f0-9]{64}` -> `[URL]`
  - `#EMAIL_[a-f0-9]{64}` -> `[EMAIL]`
  - `#PHONE_[a-f0-9]{64}` -> `[PHONE]`
- **Rationale:** Prevents models from fitting to arbitrary hash substrings while preserving the crucial signal that a URL, email, or telephone contact was provided.
- **Safety Guarantee:** No attempt was made to reverse or unhash tokens.

---

## 6. Deduplication

- **Method:** Exact matching across all content and metadata attributes (columns 2 through 18, excluding `job_id`).
- **Observed Duplication:**
  - Raw records: **17,880**
  - Exact duplicate rows removed: **281**
  - Retained unique records: **17,599**
- **Duplicate Class Breakdown:**
  - 271 legitimate duplicate rows dropped (from 17,014 down to 16,743).
  - 10 fraudulent duplicate rows dropped (from 866 down to 856).
- **Audit Logging:** Every duplicate record's `job_id`, title, and original matching `job_id` were captured in memory during processing.

---

## 7. Leakage Prevention & Partitioning

### 7.1 Template-Aware Grouping Strategy
Naive random splitting leaks company narratives, recruiter templates, and identical descriptions across train and test sets. To eliminate this:
1. Records were grouped by MD5 hash of `company_profile` (when present).
2. Listings without a company profile were grouped by MD5 hash of `description`.
3. Residual listings were isolated by `job_id`.
4. **Group Audit:** Formed **4,635 distinct template groups** (485 pure scam groups, 4,150 pure legitimate groups; 0 mixed groups).

### 7.2 Stratified Partitioning (70% Train / 15% Val / 15% Test)
- Groups were sorted and deterministically shuffled with fixed `seed = 42`.
- Groups were allocated 70% to training, 15% to validation, and 15% to test within each label class.
- **Zero Template Overlap:** Postings sharing the same company profile or identical job descriptions are strictly confined to a single partition.

### 7.3 Partition Statistics

| Split Partition | Total Records | Legitimate Records | Scam Records | Scam Prevalence (%) | Share of Corpus (%) |
|---|---|---|---|---|---|
| **Train** | **11,701** | 11,070 | 631 | 5.39% | 66.49% |
| **Validation** | **2,790** | 2,703 | 87 | 3.12% | 15.85% |
| **Test** | **3,108** | 2,970 | 138 | 4.44% | 17.66% |
| **Total Processed** | **17,599** | **16,743** | **856** | **4.86%** | **100.00%** |

---

## 8. Output Dataset

All processed artifacts are written to `data/processed/emscad/`:
1. `emscad_processed.csv` (56,446,282 bytes; 17,599 rows, 31 columns)
2. `train.csv` (36,937,590 bytes; 11,701 rows)
3. `validation.csv` (9,616,968 bytes; 2,790 rows)
4. `test.csv` (9,892,344 bytes; 3,108 rows)
5. `processing_metadata.json` (2,899 bytes)

- **Git Status:** All output files are located in `data/processed/` and remain untracked / ignored by Git in accordance with repository data governance.

---

## 9. Processing Metadata

The generated `processing_metadata.json` records complete audit provenance:
- **Pipeline:** `process_emscad.py` (version 1.0.0)
- **Execution Timestamp:** `2026-09-15T21:07:32.433701+00:00`
- **Input SHA-256:** `59253295129d8b6a27607f9904f7d4ddf4dbb0ee35e079c7eb51b58b5e62bf60`
- **Output SHA-256 (`emscad_processed.csv`):** `a3fa621f2eca11c3177c08269bbbf5066236912f6d21670e0f41a8d1ee02b539`
- **Transformation Record:** Full serialized record of deduplication, token normalization, schema transformation, and group partitioning.

---

## 10. Limitations

- **Timeframe:** Data reflects recruitment postings from 2012–2014. Contemporary fraud techniques (e.g., Telegram channels, WhatsApp tasks, UPI QR-code deposits) are absent.
- **Company Names:** EMSCAD does not provide a discrete company name column; `company` is set to null.
- **Geographic Representation:** 60.78% of postings are US-based; India-specific listings total 276 (272 legitimate, 4 scam). Modern Indian recruitment scam patterns must be supplemented through additional candidate datasets (e.g., SpamShield, specialized internship corpora).

---

## 11. Reproducibility

The entire transformation is fully reproducible via the standalone script:
```powershell
python scripts/process_emscad.py
```
- Operates strictly from the local immutable raw file.
- Requires zero external network calls or non-standard dependencies (runs on standard Python 3).
- Uses fixed random seed (`seed = 42`) guaranteeing bit-for-bit identical splits and outputs on any machine.
