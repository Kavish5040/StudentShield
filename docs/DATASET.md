# StudentShield Dataset Strategy

## 1. Purpose

StudentShield needs a carefully constructed dataset for **job/internship/recruitment scam risk assessment**. The dataset will support:
- Scam‑language detection models.
- Development and evaluation of machine‑learning classifiers.
- Rule‑based signal analysis.
- Benchmarking of detection approaches.
- Ongoing improvement and research.

**Note:** The dataset does **not** prove that an individual offer is fraudulent; it provides evidence for probabilistic risk scoring.

## 2. Dataset Objectives

- **Diversity:** Cover a wide range of industries, job types, and geographic regions (including India‑specific patterns).
- **Relevance:** Focus on real job/internship postings and documented scams.
- **Label Quality:** High‑confidence binary labels (real vs. fraudulent) with provenance.
- **Provenance:** All sources documented; original files stored immutable under `data/raw/`.
- **Reproducibility:** Versioned releases, checksum verification, and documented preprocessing steps.
- **Privacy:** No personally identifiable information (PII) beyond what is publicly posted; any PII must be scrubbed.
- **Integrity:** Prevent leakage and near‑duplicate contamination across sources.

## 3. Source Categories

| Category | Description |
|---|---|
| **Real‑world job postings** | Directly scraped from public job boards or provided by research projects (e.g., EMSCAD). |
| **Synthetic / Mixed** | Generated or heavily altered data that simulates scam patterns (e.g., Internship Scam Detection Dataset). |
| **Curated aggregates** | Collections that combine multiple sources with de‑duplication (e.g., SpamShield slice). |

## 4. Real / Synthetic / Curated Distinctions

- **Real:** Verified public postings with manual annotation.
- **Synthetic:** Entirely generated or heavily altered data; must be flagged as such.
- **Curated:** Real data that has been processed, merged, and deduplicated; provenance links retained.

## 5. Normalized Labels

- `label`: `real` or `fraudulent`.
- `source_id`: Unique identifier for the originating dataset.
- `date_posted`: ISO‑8601 date (when available).
- `location`: Normalized country/region code.
- `industry`: Controlled vocabulary (e.g., `IT`, `Healthcare`).

## 6. Common Schema

All datasets will be transformed into a unified CSV/Parquet schema with the fields listed above plus the original raw text (`job_description`). Additional optional fields (e.g., `salary`, `contact_method`) are retained when present.

## 7. Raw / Processed Separation

- **Raw data** lives under `data/raw/<dataset_name>/` and is immutable.
- **Processed data** lives under `data/processed/` and contains cleaned, normalized records ready for model training.

## 8. Cleaning Pipeline (high‑level)

1. Verify file integrity (SHA‑256 checksum).
2. Scan for PII and apply redaction.
3. Standardize dates and locations.
4. Normalize industry tags.
5. Deduplicate across datasets (exact and near‑duplicate detection).
6. Split into train/validation/test (70/15/15) with stratified sampling on `label`.

## 9. Deduplication & Leakage Prevention

- Use fuzzy hashing (e.g., MinHash) to detect near‑duplicates.
- Maintain a **deduplication log** mapping original record IDs to retained records.
- Exclude any record that appears in both training and evaluation splits.

## 10. Split Policy

- Stratified splits on label.
- Ensure no overlap with any external benchmark datasets used for evaluation.
- Reserve a held‑out set for future external validation.

## 11. India‑Specific Recruitment Scam Patterns

- Identify keywords and motifs common in Indian scams (e.g., `UPI`, `WhatsApp interview`).
- Annotate region‑specific fields where possible.
- Include a separate validation subset focused on India‑origin postings.

## 12. Candidate Evaluation Criteria (used for selection)

| Criterion | Description |
|---|---|
| Job/Internship relevance | Direct applicability to recruitment scams. |
| Real‑world usefulness | Ability to improve detection for live systems. |
| Data quality | Completeness, consistency, and minimal missing fields. |
| Label quality | Manual annotation or high‑confidence labeling process. |
| Provenance transparency | Clear source, license, and publication record. |
| License suitability | Allows research and commercial use (e.g., CC‑BY, CC0). |
| PII / privacy risk | Low risk of exposing personal data. |
| Dataset independence | Not a duplicate or mirror of another selected dataset. |
| Leakage risk | Minimal overlap with other candidates. |

## 13. Limitations

- EMSCAD data dates back to 2012‑2014 and lacks modern communication channels.
- Synthetic datasets (Candidate 7, Candidate 10) are not true ground truth.
- Some sources have incomplete licensing information.

## 14. Versioning

- Each dataset version is identified by a semantic tag (`v1.0`, `v1.1` …) and recorded checksum.
- Updates are logged in `docs/DATASET_VERSION_LOG.md`.

## 15. Privacy & Ethics

- No personal identifiers beyond what is publicly posted.
- All PII is redacted before ingestion.
- Use of data complies with the original source licenses and ethical guidelines.

## 16. Current Status

- **EMSCAD**: Canonical source verified as unavailable; fallback mirror under investigation.
- **SpamShield job_scams slice**: Ready for acquisition pending license confirmation.
- **Internship Scam Detection Dataset**: Identified as synthetic/mixed; ready for acquisition.
- No datasets have been downloaded or pre‑processed yet.
