# Internship Scam Detection Dataset Acquisition Audit

## 1. Source & Identification

- **Platform / Host:** Kaggle
- **Dataset Title:** Internship Scam Detection Dataset
- **Author / Uploader:** AI Explorer (Kaggle username: `aiexplorer77`, User ID: `10454157`)
- **Web URL:** [https://www.kaggle.com/datasets/aiexplorer77/internship-scam-detection-dataset](https://www.kaggle.com/datasets/aiexplorer77/internship-scam-detection-dataset)
- **Direct Acquisition Endpoint:** `https://www.kaggle.com/api/v1/datasets/download/aiexplorer77/internship-scam-detection-dataset`
- **Current Version:** Version 1 (Initial release)
- **Creation / Upload Date:** 2026-05-17T04:59:45.86Z
- **Usability Rating on Kaggle:** 1.0 / 1.0

---

## 2. License

- **Stated License on Kaggle:** **MIT License**
- **Permitted Uses:** Highly permissive open-source license; permits commercial use, modification, distribution, and research.
- **License Confidence:** **High** (declared directly via standard Kaggle license metadata).

---

## 3. Provenance & Nature of Data

### 3.1 Verified Facts from Source
- **Official Creator Statement:**
  > *"This dataset presents a large-scale synthetic simulation of internship and job postings designed to model realistic recruitment behavior, phishing tactics, suspicious hiring patterns, and fraudulent employment activities across multiple industries.*
  > *The dataset combines company verification signals, recruiter behavior, compensation patterns, NLP-inspired scam indicators, and trust-related features to create realistic fraud detection scenarios suitable for machine learning, cybersecurity analytics, exploratory data analysis (EDA), and business intelligence projects."*
- **Empirical Confirmation:**
  - Company names follow standard synthetic generation libraries (e.g., Faker patterns: *Russell, Medina and Evans*, *Hays-White*, *Obrien, Gonzalez and Harris*).
  - Exact uniform distributions across discrete roles (9 titles, e.g., *Frontend Developer*, *ML Engineer*, *Cybersecurity Analyst*), industries (9 domains), and locations (9 cities: *San Francisco*, *Toronto*, *New York*, *Dubai*, *Singapore*, *Bangalore*, *Berlin*, etc.).
  - High-dimensional derived scoring features (`vague_description_score`, `urgency_score`, `keyword_spam_score`, `phishing_language_score`, `emotional_manipulation_score`) are pre-computed numeric indicators rather than unstructured raw text descriptions.
- **Classification:** **Pure Synthetic Simulation** (`synthetic`).

### 3.2 Comparison with StudentShield Documentation Claims
- **Agreement:** Both `docs/DATASET_CANDIDATES.md` and `docs/DATASET_SELECTION.md` accurately identified the dataset as synthetic/simulated and mandated strict quarantine from real-world ground truth (EMSCAD).
- **Discrepancy (Volume):** Existing documentation in `docs/DATASET_CANDIDATES.md` estimated the dataset volume at `"~5,000+ entries"`. The verified Kaggle release actually contains **1,000,000 records** (173.78 MB uncompressed).
- **Overlap Family Verification:** Candidate 8 (*Internship Fraud Dataset* by `birundhaveeramani`) was verified to be an Excel workbook (`internship_fraud_dataset.xlsx`, 9.44 MB) uploaded earlier (2026-05-05) sharing the identical schema, confirming StudentShield's overlap clustering (Family C) and rejection of Candidate 8 as a redundant derivative.

---

## 4. Download & Storage Record

- **Acquisition Timestamp:** 2026-09-16T05:51:45Z (Local time: 2026-09-16 11:21:45 IST)
- **Acquisition Method:** Programmatic HTTPS retrieval from verified Kaggle API endpoint
- **Archive Received:** ZIP archive (`internship-scam-detection-dataset.zip`, 50,118,602 bytes)
- **Extracted File:** `fake_internship_detection_dataset.csv`
- **Storage Location:** `data/raw/internship/fake_internship_detection_dataset.csv`
- **Handling:** Untouched raw file; stored directly in read-only condition without transformation, column renaming, filtering, or deduplication.

---

## 5. File Integrity & Technical Specifications

- **Exact Filename:** `fake_internship_detection_dataset.csv`
- **File Format:** CSV (Comma-Separated Values, UTF-8 text encoding)
- **File Size:** 173,788,906 bytes (~165.74 MB)
- **SHA-256 Checksum:** `3463d99be6580df352928d982eac995ac466c10f037c4f9252a5ceeb8f3b1398`
- **Row Count (Header + Data):** 1,000,001 lines
- **Data Record Count:** **1,000,000 rows**
- **Column Count:** **33 columns**

---

## 6. Schema & Attribute Profile

The dataset contains 33 structured attributes:

| # | Column Name | Inferred Type | Missing Count | Missing % | Value Range / Sample Values |
|---|---|---|---|---|---|
| 1 | `posting_date` | Date (YYYY-MM-DD) | 0 | 0.00% | `2018-01-01` to `2026-09-16` |
| 2 | `internship_title` | Categorical (9) | 0 | 0.00% | *Frontend Developer*, *ML Engineer*, *UI/UX Designer*, etc. |
| 3 | `employment_type` | Categorical (4) | 0 | 0.00% | *Internship*, *Full-Time*, *Part-Time*, *Contract* |
| 4 | `work_mode` | Categorical (3) | 0 | 0.00% | *Remote*, *Hybrid*, *Onsite* |
| 5 | `industry` | Categorical (9) | 0 | 0.00% | *Healthcare*, *Software*, *EdTech*, *Marketing*, *FinTech*, etc. |
| 6 | `location` | Categorical (9) | 0 | 0.00% | *Bangalore*, *New York*, *Berlin*, *Toronto*, *Singapore*, etc. |
| 7 | `company_name` | String (Faker) | 0 | 0.00% | Generated synthetic corporate entities |
| 8 | `company_size` | Categorical (4) | 0 | 0.00% | *Startup*, *Small*, *Medium*, *Enterprise* |
| 9 | `company_age` | Numeric (Float) | 10,000 | 1.00% | 1.0 to 50.0 years |
| 10 | `linkedin_presence` | Binary (0/1) | 0 | 0.00% | `0` (40.0%), `1` (60.0%) |
| 11 | `website_available` | Binary (0/1) | 0 | 0.00% | `0` (30.0%), `1` (70.0%) |
| 12 | `domain_age_months` | Integer | 0 | 0.00% | 0 to 360 months |
| 13 | `verification_status` | Binary (0/1) | 0 | 0.00% | `0` (35.0%), `1` (65.0%) |
| 14 | `stipend` | Numeric (Float) | 10,000 | 1.00% | 0.0 to 50,000.0 |
| 15 | `unrealistic_salary_flag` | Binary (0/1) | 0 | 0.00% | Constant `0` across corpus |
| 16 | `payment_required` | Binary (0/1) | 0 | 0.00% | `0` (900,095), `1` (99,905 / 9.99%) |
| 17 | `registration_fee` | Numeric (Integer) | 0 | 0.00% | Fee demanded (0 to 5,000) |
| 18 | `job_description_length`| Integer | 0 | 0.00% | Character length (500 to 3,500) |
| 19 | `grammatical_errors` | Integer | 0 | 0.00% | Error count (0 to 15) |
| 20 | `vague_description_score` | Numeric | 0 | 0.00% | Normalized score (0 to 100) |
| 21 | `urgency_score` | Numeric | 0 | 0.00% | Normalized score (0 to 100) |
| 22 | `keyword_spam_score` | Numeric | 0 | 0.00% | Normalized score (0 to 100) |
| 23 | `fake_certificate_offer` | Binary (0/1) | 0 | 0.00% | `0` (920,170), `1` (79,830 / 7.98%) |
| 24 | `recruiter_experience_years` | Numeric (Float) | 0 | 0.00% | 0.0 to 20.0 years |
| 25 | `recruiter_email_type` | Categorical (2) | 0 | 0.00% | *Corporate* (749,433), *Free* (250,567) |
| 26 | `suspicious_email_domain` | Binary (0/1) | 0 | 0.00% | `0` (749,433), `1` (250,567) |
| 27 | `recruiter_response_time_hours`| Numeric | 0 | 0.00% | 0.5 to 72.0 hours |
| 28 | `social_media_presence` | Binary (0/1) | 0 | 0.00% | `0` (35.0%), `1` (65.0%) |
| 29 | `emotional_manipulation_score` | Numeric | 0 | 0.00% | Normalized score (0 to 100) |
| 30 | `phishing_language_score` | Numeric | 0 | 0.00% | Normalized score (0 to 100) |
| 31 | `trust_signal_score` | Numeric (Float) | 10,000 | 1.00% | Aggregate score (0.0 to 100.0) |
| 32 | `fraud_score` | Numeric (Float) | 0 | 0.00% | Synthetic risk score (0.0 to 100.0) |
| 33 | `is_fake_posting` | Binary (Target) | 0 | 0.00% | Target ground truth: `0` or `1` |

### Critical Schema Observation:
Unlike EMSCAD, this dataset **does not provide unstructured free-text job descriptions** (`job_description_length`, `vague_description_score`, and `keyword_spam_score` are pre-computed numerical features). It is primarily a tabular heuristic / behavioral dataset rather than an NLP text corpus.

---

## 7. Label Distribution

- **Label Column:** `is_fake_posting`
- **Target Values & Counts:**
  - `0` (Legitimate internship posting): **778,042** (77.8042%)
  - `1` (Fraudulent / Scam internship posting): **221,958** (22.1958%)
  - Total records: **1,000,000**
- **Missing / Null Labels:** **0**

---

## 8. Privacy & PII Assessment

- **Personal Contact Details:**
  - Phone numbers: **0** real or patterned phone numbers detected.
  - Email addresses: No explicit email strings are stored; email attributes are abstracted into high-level categories (`recruiter_email_type`: *Corporate* / *Free*, `suspicious_email_domain`: `0` / `1`).
- **Individual Identifiers:** Company names are synthetic Faker strings; no individual applicant or recruiter names are present.
- **Financial / National IDs:** Zero Aadhaar, PAN, SSN, bank accounts, or private UPI handles.
- **Privacy Risk Level:** **Zero / Negligible** (100% synthetic generation).

---

## 9. Duplicate Analysis

- **Exact Duplicate Rows across all 33 attributes:** **0**
- **Unique Rows:** **1,000,000** (100% unique row combinations).

---

## 10. Acquisition Gate Decision

- **Gate Status:** **APPROVED FOR SYNTHETIC BENCHMARKING UNDER STRICT QUARANTINE**
- **Conditions of Ingestion:**
  1. **Mandatory Synthetic Flag:** When mapped to StudentShield's schema, all records must carry `data_type: "synthetic"`.
  2. **Quarantine from Core Evaluation:** Must **NEVER** be mixed into the real-world evaluation benchmarks (EMSCAD) or reported as real-world accuracy.
  3. **Feature Role:** Ideal for training and testing tabular rule-based risk engines on specific student vulnerability vectors (unpaid registration fees, fake certificate promises, free email recruiter domains).
  4. **Unprocessed State:** The raw dataset remains untouched in `data/raw/internship/fake_internship_detection_dataset.csv`.
