# EMSCAD Raw Schema Inspection & Processing Plan

## Overview & Scope

This document details the schema inspection and proposed processing pipeline for the **Employment Scam Aegean Dataset (EMSCAD)** raw distribution file located at `data/raw/emscad/fake_job_postings.csv`. 

All findings in **Section 1** are observed facts derived directly from inspecting the raw file. All items in **Section 2** are proposed transformations for the upcoming dataset processing phase. Items in **Section 3** represent unresolved design questions requiring consensus.

---

## 1. Observed Facts from Raw EMSCAD Inspection

### 1.1 Exact 18 Column Names and Apparent Meanings

| # | Column Name | Apparent Meaning & Domain Context |
|---|---|---|
| 1 | `job_id` | Sequential integer primary key (values 1 to 17,880) assigned during dataset generation. |
| 2 | `title` | Title of the advertised job role (e.g., *Customer Service Representative*, *Software Engineer*). |
| 3 | `location` | Comma-separated geographic hierarchy formatted as `Country, State, City` (e.g., `US, NY, New York`). |
| 4 | `department` | Organizational unit, business division, or hiring team (e.g., *Engineering*, *Sales*). |
| 5 | `salary_range` | Advertised compensation bounds or pay scale (e.g., `100000-120000`, `20000-40000`). |
| 6 | `company_profile` | Narrative overview describing the hiring employer, its mission, history, and culture. |
| 7 | `description` | Comprehensive specification of role responsibilities, daily duties, and organizational context. |
| 8 | `requirements` | Prerequisites, qualifications, required skills, degree expectations, and years of experience. |
| 9 | `benefits` | Non-salary compensation perks, healthcare, paid time off, equipment allowances, or bonuses. |
| 10 | `telecommuting` | Binary indicator (`0` or `1`) denoting whether the job supports remote or work-from-home work. |
| 11 | `has_company_logo` | Binary indicator (`0` or `1`) denoting whether the job listing display featured an official company logo. |
| 12 | `has_questions` | Binary indicator (`0` or `1`) denoting whether the applicant must answer screening questions on submission. |
| 13 | `employment_type` | Categorical contract classification (e.g., *Full-time*, *Part-time*, *Contract*, *Temporary*, *Other*). |
| 14 | `required_experience`| Categorical career seniority level (e.g., *Entry level*, *Associate*, *Mid-Senior level*, *Internship*). |
| 15 | `required_education` | Categorical minimum academic credential required (e.g., *Bachelor's Degree*, *High School*). |
| 16 | `industry` | Primary industry domain classification (e.g., *Information Technology and Services*, *Oil & Energy*). |
| 17 | `function` | Primary organizational work function or occupational category (e.g., *Sales*, *Engineering*). |
| 18 | `fraudulent` | Target binary ground-truth label: `0` for verified legitimate ad, `1` for verified fraudulent ad. |

---

### 1.2 Data Types, Null Counts, and Null Rates

Computed across all 17,880 data rows:

| Column Name | Inferred Type | Null Count | Null % | Populated Count | Populated % |
|---|---|---|---|---|---|
| `job_id` | Integer | 0 | 0.00% | 17,880 | 100.00% |
| `title` | Text | 0 | 0.00% | 17,880 | 100.00% |
| `location` | Text | 346 | 1.94% | 17,534 | 98.06% |
| `department` | Text | 11,547 | 64.58% | 6,333 | 35.42% |
| `salary_range` | Text | 15,012 | 83.96% | 2,868 | 16.04% |
| `company_profile` | Text | 3,308 | 18.50% | 14,572 | 81.50% |
| `description` | Text | 0 | 0.00% | 17,880 | 100.00% |
| `requirements` | Text | 2,694 | 15.07% | 15,186 | 84.93% |
| `benefits` | Text | 7,206 | 40.30% | 10,674 | 59.70% |
| `telecommuting` | Binary (0/1) | 0 | 0.00% | 17,880 | 100.00% |
| `has_company_logo` | Binary (0/1) | 0 | 0.00% | 17,880 | 100.00% |
| `has_questions` | Binary (0/1) | 0 | 0.00% | 17,880 | 100.00% |
| `employment_type` | Categorical | 3,471 | 19.41% | 14,409 | 80.59% |
| `required_experience`| Categorical | 7,050 | 39.43% | 10,830 | 60.57% |
| `required_education` | Categorical | 8,105 | 45.33% | 9,775 | 54.67% |
| `industry` | Categorical | 4,903 | 27.42% | 12,977 | 72.58% |
| `function` | Categorical | 6,455 | 36.10% | 11,425 | 63.90% |
| `fraudulent` | Binary (0/1) | 0 | 0.00% | 17,880 | 100.00% |

**Key Observations:**
- `title`, `description`, `job_id`, and all binary metadata columns (`telecommuting`, `has_company_logo`, `has_questions`, `fraudulent`) have zero missing values.
- `salary_range` is sparse (83.96% missing), reflecting normal hiring practices where salary negotiations occur privately.
- `department` has high sparsity (64.58% missing).

---

### 1.3 Categorical Field Unique Values & Distributions

- **`telecommuting` (2 values):**
  - `0`: 17,113 (95.71%)
  - `1`: 767 (4.29%)
- **`has_company_logo` (2 values):**
  - `1`: 14,220 (79.53%)
  - `0`: 3,660 (20.47%)
- **`has_questions` (2 values):**
  - `0`: 9,088 (50.83%)
  - `1`: 8,792 (49.17%)
- **`employment_type` (5 populated categories + empty):**
  - `Full-time`: 11,620 (64.99%)
  - *(Missing / empty)*: 3,471 (19.41%)
  - `Contract`: 1,524 (8.52%)
  - `Part-time`: 797 (4.46%)
  - `Temporary`: 241 (1.35%)
  - `Other`: 227 (1.27%)
- **`required_experience` (7 populated categories + empty):**
  - *(Missing / empty)*: 7,050 (39.43%)
  - `Mid-Senior level`: 3,809 (21.30%)
  - `Entry level`: 2,697 (15.08%)
  - `Associate`: 2,297 (12.85%)
  - `Not Applicable`: 1,116 (6.24%)
  - `Director`: 389 (2.18%)
  - **`Internship`:** **381** (2.13%) — *direct relevance to student use case*
  - `Executive`: 141 (0.79%)
- **`required_education` (13 populated categories + empty):**
  - *(Missing / empty)*: 8,105 (45.33%)
  - `Bachelor's Degree`: 5,145 (28.78%)
  - `High School or equivalent`: 2,080 (11.63%)
  - `Unspecified`: 1,397 (7.81%)
  - `Master's Degree`: 416 (2.33%)
  - `Associate Degree`: 274 (1.53%)
  - `Certification`: 170 (0.95%)
  - `Some College Coursework Completed`: 102 (0.57%)
  - `Professional`: 74 (0.41%)
  - `Vocational`: 49 (0.27%)
  - `Some High School Coursework`: 27 (0.15%)
  - `Doctorate`: 26 (0.15%)
  - `Vocational - HS Diploma`: 9 (0.05%)
  - `Vocational - Degree`: 6 (0.03%)
- **`industry`:** 131 distinct non-null categories. Top categories:
  - `Information Technology and Services`: 1,734
  - `Computer Software`: 1,376
  - `Internet`: 1,062
  - `Marketing and Advertising`: 828
  - `Education Management`: 822
  - `Financial Services`: 779
- **`function`:** 37 distinct non-null categories. Top categories:
  - `Information Technology`: 1,749
  - `Sales`: 1,468
  - `Engineering`: 1,348
  - `Customer Service`: 1,229
  - `Marketing`: 830
  - `Administrative`: 630

---

### 1.4 Target Label (`fraudulent`) Values & Distribution

The label column contains exclusively two discrete string values (`0` and `1`):

- **Value `0` (Legitimate):** **17,014** postings (95.1566%)
- **Value `1` (Fraudulent):** **866** postings (4.8434%)
- **Total Valid Records:** 17,880
- **Null / Non-binary values:** **0**

---

### 1.5 Academic Anonymization Tokens

The dataset contains pre-computed SHA-256 anonymization tokens inserted by the University of the Aegean research team. These tokens replace original URLs, email addresses, and telephone numbers:

- `#URL_<64-char hex hash>` (e.g., `#URL_fbe6559afac620a3cd2c22281f7b8d0eef56a73e3d9a311e2f1ca13d081dd630`)
- `#EMAIL_<64-char hex hash>`
- `#PHONE_<64-char hex hash>`

#### Distribution Across Columns:

| Column Name | `#URL_` Count | `#EMAIL_` Count | `#PHONE_` Count | Total Anonymized Tokens |
|---|---|---|---|---|
| `company_profile` | 3,081 | 369 | 262 | 3,712 |
| `description` | 5,486 | 603 | 396 | 6,485 |
| `requirements` | 1,423 | 145 | 50 | 1,618 |
| `benefits` | 859 | 344 | 59 | 1,262 |
| **All Other Columns** | 0 | 0 | 0 | 0 |
| **Total Corpus** | **10,849** | **1,461** | **767** | **13,077** |

**Observation:** Anonymization tokens reside exclusively within the four primary free-text columns.

---

### 1.6 Parsing, Integrity, and Malformed Row Audit

- **CSV RFC 4180 Parsing:** Standard Python `csv.reader` parsed all 17,880 rows without raising any formatting exceptions or delimiter errors.
- **Column Count Consistency:** Exactly 18 columns in every row (0 mismatched rows).
- **Line Breaks inside Quotes:** Free-text columns (`description`, `company_profile`, `requirements`, `benefits`) frequently contain multi-line strings embedded within standard double-quotes (`"`). Parsing must always use standard RFC-compliant CSV tools, never line-by-line regex splits.
- **Malformed Lines:** None observed.

---

### 1.7 Exact Duplicate Analysis

1. **Across All 18 Columns (including `job_id`):**
   - Unique rows: **17,880**
   - Exact duplicates: **0**
2. **Excluding `job_id` (checking if columns 2 through 18 are identical):**
   - Unique combinations: **17,599**
   - Redundant duplicate rows: **281**
   - Distinct duplicate clusters: **246** clusters (encompassing 527 total records)
   - Breakdown of rows in duplicate clusters by label:
     - `fraudulent == 0`: 509 rows
     - `fraudulent == 1`: 18 rows

---

### 1.8 Near-Duplicates, Templates, and Mass-Posting Patterns

- **`description` Field Repetition:**
  - Distinct descriptions: 14,802
  - Repeated description instances: **3,078**
  - *Context:* Legitimate staffing agencies and corporate recruiters frequently post the exact same job description across multiple geographical regions (e.g., identical *Account Executive* descriptions in New York, Chicago, and Atlanta).
- **`title` Field Repetition:**
  - Distinct titles: 11,231
  - Repeated title instances: **6,649** (common titles: *Customer Service Representative*, *English Teacher Abroad*, *Software Engineer*).
- **`company_profile` Repetition:**
  - Distinct company profiles: 1,710
  - Missing company profiles: 3,308
  - Repeated company profiles: **12,862**
  - *Context:* Legitimate companies with dozens or hundreds of listings reuse identical boilerplate `company_profile` text.
- **Correlated Risk Signals Observed in Fraudulent Listings:**
  - Missing `company_profile`: **67.78%** of fraudulent listings lack a company profile, compared to **15.99%** of legitimate listings.
  - Missing `has_company_logo`: **67.32%** of fraudulent listings have `has_company_logo == 0`, compared to **18.09%** of legitimate listings.

---

### 1.9 Geographic and Language Distribution

- **Top Countries in `location`:**
  - `US` (United States): 10,656 (60.78% of populated)
  - `GB` (United Kingdom): 2,384 (13.60%)
  - `GR` (Greece): 940 (5.36%)
  - `CA` (Canada): 457 (2.61%)
  - `DE` (Germany): 383 (2.18%)
  - `NZ` (New Zealand): 333 (1.90%)
  - `IN` (India): **276** total (272 legitimate, 4 fraudulent)
  - `AU` (Australia): 214 (1.22%)
  - `PH` (Philippines): 132 (0.75%)
  - `NL` (Netherlands): 127 (0.72%)
- **Language Character Profile:**
  - Predominantly English. Non-ASCII characters (smart punctuation, typographic apostrophes, currency symbols) appear in 13,954 rows.
  - Greek script characters (`[\u0370-\u03FF]`) are present in only 72 rows.

---

## 2. Proposed Future Transformations (PROPOSAL ONLY)

### 2.1 Mapping to StudentShield Common Schema (17 Attributes)

| Unified Field | Proposed Source / Derivation from EMSCAD | Transformation Rule | Expected Type |
|---|---|---|---|
| `id` | `job_id` | Prefix with source slug: `f"emscad_{job_id}"` (e.g., `emscad_1`). | String |
| `text` | `title`, `company_profile`, `description`, `requirements`, `benefits` | Assembled composite text block (see Section 2.3). | Text |
| `company` | *(None in EMSCAD)* | Set to `null` (or extract via regex/NER heuristic where possible). | String / Null |
| `email` | `description`, `company_profile` | Set to `null` (or capture unanonymized contact email if found). | String / Null |
| `website` | `company_profile`, `description` | Set to `null` (original URLs were anonymized to `#URL_`). | String / Null |
| `phone` | `description`, `company_profile` | Set to `null` (original phones were anonymized to `#PHONE_`). | String / Null |
| `upi` | *(None in EMSCAD)* | Set to `null` (UPI did not exist in 2012–2014). | String / Null |
| `fee_requested`| Text analysis / Heuristic | Set to `false` by default; flag `true` if text explicitly mentions upfront fee keywords. | Boolean / Null |
| `label` | `fraudulent` | Map `'0'` -> `'real'`, `'1'` -> `'scam'` (or `'fraudulent'`). | Categorical |
| `reason` | `fraudulent` | Descriptive provenance label: `"EMSCAD ground-truth annotation (Vidros et al., 2017)"`. | String |
| `source` | Static constant | `"emscad"` | Categorical |
| `source_id` | `job_id` | Cast raw `job_id` as string: `str(job_id)`. | String |
| `data_type` | Static constant | `"real"` (authentic historical postings). | Categorical |
| `original_label`| `fraudulent` | Exact raw string value: `"0"` or `"1"`. | String |
| `risk_signals` | Metadata flags | JSON object capturing: `has_company_logo`, `has_questions`, `telecommuting`, `has_company_profile`, `salary_range_provided`. | JSON / Dict |
| `language` | Derived | Default to `"en"` (or run fasttext / langdetect). | String |
| `country` | `location` | Parse first segment of `location` string (e.g., `"US"`, `"GB"`, `"IN"`). Set `null` if missing. | String / Null |

---

### 2.2 Field Retention, Transformation, and Exclusion Proposal

#### Retained in Core Text Assembly:
- `title`, `company_profile`, `description`, `requirements`, `benefits` -> Concatenated into the primary `text` representation used for semantic analysis, feature extraction, and model training.

#### Retained as Structured Metadata / Risk Signals:
- `job_id` -> Retained as `source_id` and incorporated into `id`.
- `fraudulent` -> Retained as `original_label` and normalized into `label`.
- `location` -> Country code parsed into `country`.
- `has_company_logo`, `has_questions`, `telecommuting` -> Encoded into the `risk_signals` JSON block.
- `employment_type`, `required_experience` -> Stored in auxiliary metadata to support internship-specific filtering (`required_experience == 'Internship'`).

#### Proposed for Exclusion from Direct Tabular Schema:
- `department`: 64.58% missing; high noise. Can be appended to text if populated, but excluded from structured columns.
- `salary_range`: 83.96% missing; high noise in format (ranges, hourly, annual). Captured in `risk_signals` as `has_salary_specified`.
- `required_education`: 45.33% missing; weak correlation with scam patterns.
- `industry` & `function`: Excluded from primary tabular schema, preserved in raw archive.

---

### 2.3 Proposed Text Assembly Strategy

To ensure NLP models receive comprehensive context while maintaining consistency, the assembled `text` field should follow a standard tagged template:

```text
Title: <title>
Company Profile: <company_profile>
Job Description: <description>
Requirements: <requirements>
Benefits: <benefits>
```
*Missing sections are omitted or left blank rather than outputting null markers.*

---

### 2.4 Handling Anonymized Tokens in NLP Preprocessing

The 13,077 SHA-256 anonymized tokens (`#URL_<hash>`, `#EMAIL_<hash>`, `#PHONE_<hash>`) present an important design choice:
- **Proposal:** Replace specific 64-character hex strings with standardized generic tokens:
  - `#URL_[a-f0-9]+` -> `[URL]`
  - `#EMAIL_[a-f0-9]+` -> `[EMAIL]`
  - `#PHONE_[a-f0-9]+` -> `[PHONE]`
- **Rationale:** Replacing arbitrary hash digests with clean entity tokens prevents language models from learning spurious correlations with hash substrings while preserving the structural signal that a link or contact was provided.

---

### 2.5 Deduplication and Split Strategy

1. **Exact Duplicate Removal:**
   - Drop the 281 exact duplicate rows (where columns 2–18 are identical), retaining the first occurrence.
2. **Template Near-Duplicate Mitigation:**
   - When constructing train/validation/test splits, split on **company/description clusters** (or group by `company_profile` hash) rather than naive random sampling.
   - *Reason:* If a company posts 50 identical job listings and 40 are placed in train and 10 in test, evaluation metrics will suffer from severe data leakage. Grouped splitting prevents this leakage.

---

## 3. Unresolved Questions & Decision Points

1. **Company Name Extraction:**
   - *Question:* EMSCAD contains no `company_name` column. Should StudentShield leave `company` as `null`, or run Named Entity Recognition (NER) / heuristic regex on `company_profile` to extract approximate company names?
2. **Near-Duplicate Retention vs. Removal:**
   - *Question:* Should listings sharing identical descriptions but different locations be completely deduplicated down to 1 instance, or retained with a group identifier for clustered cross-validation?
3. **Normalized Label Taxonomy:**
   - *Question:* Does StudentShield use `real` / `scam`, or `legitimate` / `fraudulent` across all datasets?
4. **Anonymized Token Replacement:**
   - *Question:* Should `#URL_<hash>` tokens be replaced with `[URL]` during normalization, or should raw hashes be preserved in the `text` field?
5. **Auxiliary Metadata Persistence:**
   - *Question:* Should EMSCAD-specific metadata (`has_company_logo`, `required_experience`) be stored in a flexible JSON `metadata` / `risk_signals` column in `data/processed/`, or strictly pruned to the 17 core columns?

---

## Summary Statement

This plan establishes the structural baseline for normalizing EMSCAD into StudentShield's unified data architecture without modifying any raw files or prematurely executing transformations. All proposed processing steps adhere to the data governance standards established in `PROJECT_RULES.md` and `docs/DATASET.md`.
