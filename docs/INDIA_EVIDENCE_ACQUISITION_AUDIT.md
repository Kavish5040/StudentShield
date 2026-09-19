# India Evidence Acquisition Audit

## Overview
This document records the acquisition audit for the India‑specific curated evidence layer used in the StudentShield project. The evidence consists of publicly‑available advisories and press releases from Indian governmental and public sector authorities that document real‑world job‑related recruitment scams.

> [!IMPORTANT]
> **Categorical Distinctions & Scope of this Layer:**
> - **Authoritative Public Evidence:** Official advisories and press releases published by Indian government agencies (I4C, PIB/Department of Posts, AAI).
> - **Curated Evidence Records:** Structured JSONL records extracted directly from the authentic text of verified government advisories (`data_type = "curated"`).
> - **Real-World Incident Data:** Historical job postings with individual ground-truth outcomes (e.g., EMSCAD). This curated evidence layer is **not** an incident-level dataset.
> - **Synthetic Data:** Generative simulation data (e.g., AI Explorer dataset). The curated evidence layer contains **no synthetic data** and must remain strictly quarantined from synthetic sets.
> - **Non-Proof Notice:** This dataset corroborates recurring recruitment scam mechanisms recognized by Indian authorities; it does **not** constitute proof that any individual job offer evaluated by StudentShield is fraudulent.

---

## Sources Audit

### ✅ Verified Sources (Acquired, Extracted & Validated)

| # | Agency / Organization | Document Title | Publication Date | Source URL | Local Raw Filename | Size (bytes) | SHA-256 Checksum |
|---|---|---|---|---|---|---|---|
| 1 | Indian Cyber Crime Coordination Centre (I4C) | Rise in “Fake CAPTCHA Filling Jobs” based cybercrime | 2025‑04‑08 | `https://cybercrime.gov.in/Webform/theme/resources/advisories/ADVISORY%20TAU-ADV-004_Captcha%20Filling%20Fraud_08.04.2025.pdf` | `i4c_captcha_filling_fraud_advisory_20250408.pdf` | 454,840 | `ddc3af554e0bf09cdf361a55f4b530cd0dcb820703198175851d8e31947f589d` |
| 2 | Indian Cyber Crime Coordination Centre (I4C) | Fraudsters sending Fake Job Offer SMSs to perpetrate Cybercrime | 2022‑08‑29 | `https://cybercrime.gov.in/Webform/theme/resources/advisories/FraudsterssendingFakeJobOfferSMSstoperpetrateCybercrime.pdf` | `i4c_fake_job_sms_advisory_20220829.pdf` | 414,945 | `c09c42351be2a82a4c84561003093c316ebc3eb78a4c872ce57ee90eb7c550a5` |
| 3 | Press Information Bureau (PIB) – India Post / Department of Posts | Postal Department issues advisory warning about Fake job rackets | 2023‑10‑21 | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1969732&lang=2&reg=48` | `pib_india_post_fake_job_rackets_1969732.html` | 72,659 | `5268a2cfaa823a62b7baa3d2338dc8153595d894bfde70ad0dcc75d1977d6bb5` |
| 4 | Airports Authority of India (AAI) | Beware of the fraudulent job offers in the name of AAI | 2023‑11‑13 | `https://www.aai.aero/sites/default/files/press_release_news/Press-%20fraudulent%20job%20offers.pdf` | `aai_fraudulent_job_offers_press_release_20231113.pdf` | 140,296 | `4eea1571732bed29b8715e77d5ae63c3d4bb14e828c09097617a0c53aff9cc0b` |

*Secondary landing page preserved for provenance:*
- **AAI Official Notice Page:** `https://www.aai.aero/en/node/388945` saved as `aai_node_388945_landing_page.html` (85,030 bytes; SHA-256: `27836da8a643f8b9244b3a06ed28652ac278a7156629eb5ac94cfa7fa156e197`).
*Source discovery notes:*
- **Source 2 (I4C Fake Job SMS):** The PDF URL was discovered from the official I4C Advisory index page on cybercrime.gov.in; it was not guessed or constructed manually.

---

### ❌ Unverified Entries (Excluded — Retained for Traceability)

The following entries appeared in earlier speculative drafts. No authoritative matching document was verified at the recorded URL. They have been strictly excluded from the ingestion pipeline.

| # | Agency / Organization | Previously Recorded Title | Previously Recorded Date | Previously Recorded URL | Verification Status |
|---|---|---|---|---|---|
| 5 | Ministry of Labour & Employment | Scam alerts on recruitment agencies | 2024‑03‑15 | `https://labour.gov.in/scam-alerts/recruitment-agencies-2024.pdf` | ❌ **UNVERIFIED** — No authoritative matching document was confirmed at the recorded URL. The title, date, and URL were not substantiated against any official publication. Not ingested. |
| 6 | Ministry of External Affairs – Indian Embassies | Warning on overseas job scams targeting Indian nationals | 2022‑11‑05 | `https://mea.gov.in/press-releases/overseas-job-scams.pdf` | ❌ **UNVERIFIED** — No authoritative matching document was confirmed at the recorded URL. General MEA overseas‑employment informational pages are not substitutes for this missing advisory. Not ingested. |

---

## Local Acquisition & Artifacts Inventory

All acquired raw assets and structured outputs reside in `data/raw/india_evidence/`:

```
data/raw/india_evidence/
├── .gitkeep
├── aai_fraudulent_job_offers_press_release_20231113.pdf   (140,296 bytes)
├── aai_node_388945_landing_page.html                       (85,030 bytes)
├── i4c_captcha_filling_fraud_advisory_20250408.pdf         (454,840 bytes)
├── i4c_fake_job_sms_advisory_20220829.pdf                  (414,945 bytes)
├── india_evidence.jsonl                                    (13,278 bytes, 4 records)
├── india_evidence_metadata.json                            (3,895 bytes, audit summary)
└── pib_india_post_fake_job_rackets_1969732.html            (72,659 bytes)
```

Raw source documents and generated JSON/JSONL files are ignored by git in accordance with `.gitignore` (`data/raw/**`).

---

## Common Schema Implementation

Every record in `india_evidence.jsonl` conforms strictly to the 17-field StudentShield Common Schema:

| Field | Type | India Curated Layer Value / Rule |
|---|---|---|
| `id` | string | Unique record ID (`in_curated_i4c_001`, `in_curated_i4c_002`, `in_curated_pib_001`, `in_curated_aai_001`) |
| `text` | string | Verbatim clean extracted text from the official advisory |
| `company` | string | `""` (Empty; advisories warn of scam patterns, no fabricated entity names) |
| `email` | string | `""` (Empty; no individual scammer emails fabricated) |
| `website` | string | `""` (Empty; no individual scammer domains fabricated) |
| `phone` | string | `""` (Empty; no individual phone numbers fabricated) |
| `upi` | string | `""` (Empty; no individual UPI IDs fabricated) |
| `fee_requested` | string | `"yes"` (All 4 advisories describe advance/registration/processing fee demands) |
| `label` | string | `"suspicious"` (Assigned because official advisories describe fraudulent schemes) |
| `reason` | string | Concise summary of the documented scam pattern and agency advisory |
| `source` | string | Authority acronym (`i4c`, `pib`, `aai`) |
| `source_id` | string | Stable identifier (`I4C-TAU-ADV-004-2025`, `I4C-CYBER-160-2022`, `PIB-POST-1969732-2023`, `AAI-PR-25-2023`) |
| `data_type` | string | `"curated"` (Mandatory constant for all records in this layer) |
| `original_label` | string | Preserves the authentic title/terminology of the government document |
| `risk_signals` | list[str] | Strictly supported signals extracted from source text |
| `language` | string | `"en"` (Official English publications) |
| `country` | string | `"IN"` (Mandatory constant) |

### Record Breakdown & Supported Risk Signals

1. **`in_curated_i4c_001` (I4C CAPTCHA Filling Fraud):**
   - *Risk Signals:* `["upfront_fee_requested", "unrealistic_earnings", "task_fraud", "fee_for_training_software", "denied_withdrawals", "fabricated_agreements"]`
   - *Extracted text length:* 2,541 characters
2. **`in_curated_i4c_002` (I4C Fake Job Offer SMS):**
   - *Risk Signals:* `["unsolicited_sms_offer", "whatsapp_redirection", "malicious_link", "advance_fee_requested", "personal_data_theft", "unrealistic_daily_salary", "urgency"]`
   - *Extracted text length:* 3,331 characters
3. **`in_curated_pib_001` (PIB / India Post Recruitment Rackets):**
   - *Risk Signals:* `["impersonation_government_agency", "fake_selection_order", "unauthorized_logo_usage", "pre_employment_fee_solicitation", "fraudulent_offer_letter"]`
   - *Extracted text length:* 2,079 characters
4. **`in_curated_aai_001` (Airports Authority of India Job Offers):**
   - *Risk Signals:* `["impersonation_public_sector", "promising_jobs_for_payment", "social_media_misinformation", "sensitive_financial_info_requested", "fake_recruitment_advertisement"]`
   - *Extracted text length:* 1,591 characters

---

## Deterministic Validation Audit

Deterministic validation was executed via `scripts/collect_india_evidence.py`. All checks passed:

- [x] **Valid JSONL Structure:** All 4 lines parsed as valid JSON objects.
- [x] **Required Fields Present:** All 17 schema fields populated on all records.
- [x] **Data Type Integrity:** `data_type == "curated"` for 100% of records.
- [x] **Country Integrity:** `country == "IN"` for 100% of records.
- [x] **Zero Fabricated Identifiers:** `company`, `email`, `website`, `phone`, and `upi` are empty strings (`""`) across all records.
- [x] **No Duplicate Record IDs:** All IDs are unique.
- [x] **Source Provenance Mapping:** Every `source_id` corresponds to a verified, downloaded source.
- [x] **Non-Empty Authentic Text:** All records contain authentic text (> 1,500 chars).
- [x] **Zero Download Failures:** 4 attempted, 4 downloaded successfully (HTTP 200).
- [x] **Overall Validation Result:** `all_checks_passed = true`.

---

## Dataset Isolation & Safety Guarantees

1. **EMSCAD Isolation:** These 4 curated records are **not** added to the EMSCAD train, validation, or test partitions. EMSCAD remains historical real-world data (`data_type = "real"`).
2. **AI Explorer Isolation:** These records are **not** merged into the synthetic internship dataset (`data_type = "synthetic"`).
3. **Downstream Usage:** The India curated evidence layer is reserved for India-specific validation tests, pattern/rule alignment, and domain knowledge evaluation in subsequent StudentShield milestones.

