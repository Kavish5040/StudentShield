# EMSCAD Acquisition Audit

## 1. Source

- **Platform / Host:** Kaggle
- **Dataset Title:** Real / Fake Job Posting Prediction
- **Author / Uploader:** Shivam Bansal (`shivamb`)
- **Web URL:** [https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction)
- **Direct Acquisition Endpoint:** `https://www.kaggle.com/api/v1/datasets/download/shivamb/real-or-fake-fake-jobposting-prediction`
- **Original Academic Attribution:** University of the Aegean, Laboratory of Information and Communication Systems Security (Vidros, Kolias, Kambourakis, & Akoglu, *Automatic Detection of Online Recruitment Frauds: Characteristics, Methods, and a Public Dataset*, Future Internet 2017, 9(1), 6; DOI: 10.3390/fi9010006).

---

## 2. License

- **Stated License on Distribution Page:** CC0: Public Domain (as declared on Kaggle by Shivam Bansal).
- **Original Canonical Academic License:** Open research dataset for academic and benchmark purposes (Future Internet / MDPI open-access publication).
- **License Confidence:** **Medium**
  - *Distinction:* While Kaggle lists the distribution under CC0, the original work derives from the University of the Aegean research team. Formal attribution to Vidros et al. is preserved and maintained in StudentShield documentation to uphold academic and intellectual property standards.

---

## 3. Download Record

- **Acquisition Timestamp:** 2026-09-15T20:19:52Z (Local time: 2026-09-16 01:49:52 IST)
- **Acquisition Method:** Programmatic HTTPS retrieval from Kaggle API endpoint
- **Archive Format Received:** Single-member ZIP archive (`real-or-fake-fake-jobposting-prediction.zip`, 16,868,281 bytes)
- **Extracted Raw File:** `fake_job_postings.csv`
- **Storage Location:** `data/raw/emscad/fake_job_postings.csv`
- **Handling:** Untouched raw file; stored in read-only condition without transformation, renaming, or column modification.

---

## 4. File Integrity

- **Exact Filename:** `fake_job_postings.csv`
- **File Format:** CSV (Comma-Separated Values, RFC 4180 compliant, UTF-8 text encoding)
- **File Size:** 50,061,601 bytes (~47.74 MB)
- **SHA-256 Checksum:** `59253295129d8b6a27607f9904f7d4ddf4dbb0ee35e079c7eb51b58b5e62bf60`
- **Integrity Verification:** 100% of rows parse cleanly with zero column-count mismatches. No truncated lines or corrupted records detected.

---

## 5. Dataset Structure

- **Total Row Count (including header):** 17,881 lines
- **Total Data Records:** 17,880 rows
- **Total Columns:** 18 columns
- **Exact Column Names:**
  1. `job_id` (Integer identifier, 1 to 17880)
  2. `title` (String, job advertisement title)
  3. `location` (String, country/state/city notation, e.g., `US, NY, New York`)
  4. `department` (String, hiring team/unit)
  5. `salary_range` (String, salary bounds or pay scale)
  6. `company_profile` (String, organization overview)
  7. `description` (String, core job specification and duties)
  8. `requirements` (String, candidate qualifications and prerequisites)
  9. `benefits` (String, compensation perks and offerings)
  10. `telecommuting` (Binary flag, `0` or `1`)
  11. `has_company_logo` (Binary flag, `0` or `1`)
  12. `has_questions` (Binary flag, `0` or `1`)
  13. `employment_type` (Categorical, e.g., `Full-time`, `Part-time`, `Contract`)
  14. `required_experience` (Categorical, e.g., `Entry level`, `Mid-Senior level`)
  15. `required_education` (Categorical, e.g., `Bachelor's Degree`, `High School`)
  16. `industry` (Categorical, e.g., `Information Technology and Services`)
  17. `function` (Categorical, e.g., `Engineering`, `Sales`, `Administrative`)
  18. `fraudulent` (Target label, binary `0` or `1`)

### Field Completeness & Missing Value Profile

| Column Name | Missing Count | Missing Percentage | Integrity Assessment |
|---|---|---|---|
| `job_id` | 0 | 0.00% | Complete primary key |
| `title` | 0 | 0.00% | Mandatory text present |
| `location` | 346 | 1.94% | Highly populated |
| `department` | 11,547 | 64.58% | Optional field |
| `salary_range` | 15,012 | 83.96% | Frequently omitted in legitimate ads |
| `company_profile` | 3,308 | 18.50% | High signal for authenticity |
| `description` | 0 | 0.00% | 100% complete core text |
| `requirements` | 2,694 | 15.07% | Expected job specification |
| `benefits` | 7,206 | 40.30% | Standard optional field |
| `telecommuting` | 0 | 0.00% | Binary flag complete |
| `has_company_logo` | 0 | 0.00% | High signal heuristic flag |
| `has_questions` | 0 | 0.00% | Binary flag complete |
| `employment_type` | 3,471 | 19.41% | Standard job metadata |
| `required_experience`| 7,050 | 39.43% | Standard job metadata |
| `required_education` | 8,105 | 45.33% | Standard job metadata |
| `industry` | 4,903 | 27.42% | Standard job metadata |
| `function` | 6,455 | 36.10% | Standard job metadata |
| `fraudulent` | 0 | 0.00% | 100% complete target label |

---

## 6. Label Distribution

- **Label Column:** `fraudulent`
- **Observed Label Breakdown:**
  - `0` (Legitimate): **17,014** records (95.1566%)
  - `1` (Fraudulent): **866** records (4.8434%)
- **Class Imbalance Ratio:** ~19.6 : 1 (legitimate to fraudulent)
- **Null / Unrecognized Labels:** 0 records

---

## 7. Comparison With Academic EMSCAD Reference

| Property | Published EMSCAD Specification (Vidros et al., 2017) | Observed in Downloaded Mirror File | Verification Status |
|---|---|---|---|
| Total Postings | 17,880 | 17,880 | **Exact Match** |
| Legitimate Postings (`0`) | 17,014 | 17,014 | **Exact Match** |
| Fraudulent Postings (`1`) | 866 | 866 | **Exact Match** |
| Column Count | 18 | 18 | **Exact Match** |
| Target Column Name | `fraudulent` | `fraudulent` | **Exact Match** |
| Data Collection Window | 2012–2014 (Workable platform) | Consistent with 2012–2014 postings | **Consistent** |
| Specialized Token Anonymization | SHA-256 tokens (`#URL_...`, `#EMAIL_...`, `#PHONE_...`) | Verified present: `#URL_` (10,849), `#EMAIL_` (1,461), `#PHONE_` (767) | **Exact Match** |

**Discrepancy Evaluation:** Zero discrepancies identified. The downloaded dataset strictly aligns with the published academic EMSCAD benchmark.

---

## 8. Provenance Assessment

- **Nature of File:** Confirmed raw EMSCAD copy (not a synthetic alteration or lossy derivative).
- **Distinction of Evidence:**
  1. *Claims by Source Page:* Shivam Bansal’s Kaggle page describes the dataset as real/fake job postings harvested from EMSCAD and lists CC0.
  2. *Observed Properties:* The file contains the full 17,880 records with the exact 17,014 / 866 split and retains the specific `#URL_<sha256>`, `#EMAIL_<sha256>`, and `#PHONE_<sha256>` token markers implemented by the University of the Aegean researchers.
  3. *Academic Reference Alignment:* Conforms precisely to the feature schema, record counts, and imbalance statistics reported in Future Internet 2017, 9(1), 6.
- **Provenance Confidence:** **High**

---

## 9. Privacy / PII Assessment

- **Anonymization State:** The University of the Aegean researchers pre-anonymized URLs, email addresses, and phone numbers in the raw corpus using SHA-256 hex tokens (e.g., `#URL_fbe6559afac620a3cd2c22281f7b8d0eef56a73e3d9a311e2f1ca13d081dd630`).
- **Residual Contact Mentions:** A negligible number of generic institutional organizational emails (e.g., `jobs@valorservices.com`) remain in public text bodies, typical of public job boards.
- **High-Risk PII:** No personal national identification numbers (SSN, Aadhaar, PAN), residential addresses, or private banking details were detected.
- **Risk Level:** **Low**

---

## 10. Acquisition Gate Decision

- **Gate Status:** **APPROVED FOR PROCESSING**
- **Justification:**
  - File integrity verified with SHA-256 hash `59253295129d8b6a27607f9904f7d4ddf4dbb0ee35e079c7eb51b58b5e62bf60`.
  - Row and column counts match the canonical academic EMSCAD reference 100%.
  - Provenance verified as genuine raw EMSCAD through presence of canonical anonymization tokens.
  - File is stored immutable under `data/raw/emscad/fake_job_postings.csv`.

---

## 11. Next Steps

1. Maintain `data/raw/emscad/fake_job_postings.csv` in read-only condition.
2. Proceed to acquisition of candidate 10 (SpamShield `job_scams` slice) and candidate 7 (AI Explorer internship set) following their respective acquisition gates.
3. Design and implement the normalization pipeline in `backend/data/` to map raw fields into StudentShield’s unified schema under `data/processed/`.
