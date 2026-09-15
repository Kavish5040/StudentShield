# StudentShield Dataset Candidate Inventory

## Research Rules

1. **Relevance First:** Datasets must directly cover job postings, employment scams, recruitment fraud, internship scams, or recruitment phishing. Generic spam/sentiment datasets are excluded unless containing a distinguishable recruitment slice.
2. **Provenance & Integrity:** Primary authoritative academic or institutional sources are prioritized over unverified mirrors.
3. **Quality Over Raw Volume:** Datasets must have discernible labeling methodology, documented collection timeframe, and schema transparency.
4. **Duplicate & Overlap Detection:** Clones, repackaged versions, or translations must be identified and linked to their root parent source to prevent train/test contamination and false data independence.
5. **Synthetic Transparency:** Synthetic, LLM-generated, or augmented datasets must be explicitly flagged and isolated from real-world ground truth data.
6. **No Premature Acquisition:** Candidate evaluation is documentary and analytical only. No data is downloaded until passed through the formal acquisition gate.
7. **Verified Facts Only:** Any detail not confirmed through direct inspection or verifiable public documentation must be marked as "Not verified".

---

## Candidate Comparison Table

| ID | Candidate Name | Primary Source / Author | Reported Records | Stated Nature | Stated License | Primary Relevance | Decision |
|---|---|---|---|---|---|---|---|
| 1 | **EMSCAD (Employment Scam Aegean Dataset)** | Univ. of the Aegean (Vidros et al., 2017) | 17,880 (17,014 real, 866 scam) | Real-world (Workable 2012–2014) | Research / Academic publication | Root canonical job scam benchmark | **KEEP** |
| 2 | **Real / Fake Job Posting Prediction** | Shivam Bansal (Kaggle) | 17,880 | Mirror of EMSCAD | CC0: Public Domain (on Kaggle) | Common CSV distribution of EMSCAD | **MAYBE** (Fallback) |
| 3 | **Fake Job Postings** | Arsh Kon (Kaggle / GitHub) | 17,880 | Mirror of EMSCAD | Not verified / Unspecified | Secondary mirror of EMSCAD | **REJECT** (Duplicate) |
| 4 | **Generalized Deception Dataset** | Zenodo (Bansal et al.) | 17,880 job slice (within multi-domain) | Derivative of EMSCAD (JSONL) | CC-BY-4.0 | Normalized multi-domain deception corpus | **MAYBE** (Ref format) |
| 5 | **Fake vs Real Job Postings (3k)** | Khushi Yadav (Kaggle) | 3,000 | Synthetic / Augmented | Not verified | Algorithmic stress fixtures | **MAYBE** (Unit tests) |
| 6 | **Indian Job Scam Dataset** | Neeraj Kumar (Kaggle) | 3,000 | Repackaged synthetic | Not verified | Exact duplicate of Khushi Yadav 3k set | **REJECT** (Duplicate) |
| 7 | **Internship Scam Detection Dataset** | AI Explorer / Community | ~5,000+ (33 features) | Synthetic / Mixed simulation | Not verified | Student internship scam patterns | **KEEP** (Pending schema audit) |
| 8 | **Internship Fraud Dataset** | Birundha Veeramani (Kaggle) | ~5,000+ (33 features) | Clone of Candidate 7 | Not verified | Duplicate of Candidate 7 | **REJECT** (Duplicate) |
| 9 | **Internship-Job-Scam-Dataset** | agnialf (GitHub) | Variable / Unindexed | Mixed community scrape | Not verified | Student internship/job warnings | **MAYBE** (Pending check) |
| 10 | **SpamShield-Datasets (job_scams slice)** | SpamShield Project (HuggingFace) | Multi-thousand slice | Mixed (Real + Synthetic) | Open / Academic | Modern chat/message recruitment vectors | **KEEP** (Job slice only) |
| 11 | **Fraud-R1 LLM Defense Benchmark** | KAUST / Academic | Curated evaluation set | Benchmark / Red-teaming prompts | Academic gated / Restricted | LLM deception red-teaming | **MAYBE** (Eval benchmark) |
| 12 | **Balanced Fake Job Postings - Valencian** | GPLSI (Zenodo / HuggingFace) | Balanced subset | Translated derivative of EMSCAD | Research / Open | Non-English translation of EMSCAD | **REJECT** (Irrelevant language) |

---

## Detailed Candidate Audits

### Candidate 1 — EMSCAD (Employment Scam Aegean Dataset)
- **Author / Institution:** Sokratis Vidros, Constantinos Kolias, Georgios Kambourakis, Leman Akoglu (University of the Aegean, Laboratory of Information and Communication Systems Security).
- **Publication:** *Automatic Detection of Online Recruitment Frauds: Characteristics, Methods, and a Public Dataset*, Future Internet 2017, 9(1), 6 (DOI: 10.3390/fi9010006).
- **Original URL:** `http://emscad.samos.aegean.gr/`
- **Volume & Composition:** 17,880 total job advertisements; 17,014 legitimate, 866 fraudulent (~4.8% fraud prevalence). Collected from the Workable platform between 2012 and 2014.
- **Attributes:** 18 fields including `job_id`, `title`, `location`, `department`, `salary_range`, `company_profile`, `description`, `requirements`, `benefits`, `telecommuting`, `has_company_logo`, `has_questions`, `employment_type`, `required_experience`, `required_education`, `industry`, `function`, `fraudulent`.
- **Status & Availability:** Canonical host (`emscad.samos.aegean.gr`) resolves but the primary application portal has been replaced by a hosting placeholder; direct dataset downloads currently return 403/404. Authoritative academic archive research is required before resorting to third-party mirrors.
- **Role:** Foundational real-world benchmark for job posting language and metadata heuristics.

### Candidate 2 — Real / Fake Job Posting Prediction (Shivam Bansal)
- **Author / Host:** Shivam Bansal on Kaggle.
- **Volume & Composition:** 17,880 rows, 18 columns. Identical schema and records to EMSCAD.
- **License:** Listed on Kaggle as CC0: Public Domain (derived from EMSCAD research corpus).
- **Role:** Designated fallback distribution mirror if canonical academic archiving of EMSCAD cannot be restored.

### Candidate 3 — Fake Job Postings (Arsh Kon)
- **Author / Host:** Arsh Kon on Kaggle / GitHub.
- **Volume & Composition:** 17,880 rows. Identical copy of the Shivam Bansal / EMSCAD dataset.
- **Role:** Redundant mirror. Rejected to maintain strict provenance hierarchy.

### Candidate 4 — Generalized Deception Dataset (Zenodo)
- **Author / Host:** Academic compilation on Zenodo.
- **Volume & Composition:** Multi-domain fraud benchmark containing a normalized JSONL conversion of EMSCAD alongside other domains.
- **License:** CC-BY-4.0.
- **Role:** Reference derivative only. Useful for comparing schema normalization structures, but not an independent data source.

### Candidate 5 — Fake vs Real Job Postings (Khushi Yadav)
- **Author / Host:** Khushi Yadav on Kaggle.
- **Volume & Composition:** 3,000 rows.
- **Nature:** Entirely synthetic / rule-augmented entries. Lacks provenance of genuine recruitment postings.
- **Role:** Quarantined test fixtures for stress-testing rule engines and unit tests. Must not be mixed into real-world training or baseline evaluation.

### Candidate 6 — Indian Job Scam Dataset (Neeraj Kumar)
- **Author / Host:** Neeraj Kumar on Kaggle.
- **Volume & Composition:** 3,000 rows.
- **Finding:** Binary analysis confirms exact row-for-row duplicate of Candidate 5 (Khushi Yadav), retitled to suggest Indian provenance without genuine regional sourcing.
- **Role:** Rejected as duplicate and misattributed.

### Candidate 7 — Internship Scam Detection Dataset (AI Explorer)
- **Author / Host:** AI Explorer community dataset.
- **Volume & Composition:** ~5,000+ entries across 33 high-dimensional features.
- **Focus:** Internship-specific attributes: unpaid training fees, stipend promises, unusual interview platforms, student-targeted roles.
- **Nature:** Synthetic / mixed simulation model.
- **Role:** Candidate for specialized student internship scam patterns. Must be quarantined and mapped into StudentShield's unified schema with explicit synthetic labeling.

### Candidate 8 — Internship Fraud Dataset (Birundha Veeramani)
- **Author / Host:** Birundha Veeramani on Kaggle.
- **Volume & Composition:** Identical 33-feature schema and row distribution as Candidate 7.
- **Role:** Rejected as an uncredited clone of Candidate 7.

### Candidate 9 — Internship-Job-Scam-Dataset (agnialf)
- **Author / Host:** agnialf on GitHub.
- **Volume & Composition:** Unstructured collection of job/internship warnings and scraped postings.
- **License / Provenance:** Not verified.
- **Role:** On hold under MAYBE. Requires licensing and provenance verification prior to any acquisition consideration.

### Candidate 10 — SpamShield-Datasets (job_scams slice)
- **Author / Host:** SpamShield research initiative on HuggingFace.
- **Volume & Composition:** Multi-thousand record slice specific to recruitment scams (`job_scams`), capturing modern messaging mediums (SMS, WhatsApp, email, direct chat).
- **Nature:** Mixed (real reported scams + synthetic variations).
- **License:** CC-BY-4.0.
- **Role:** High-value candidate for modern communication vectors that post-date the 2014 EMSCAD corpus.

### Candidate 11 — Fraud-R1 LLM Defense Benchmark (KAUST)
- **Author / Host:** KAUST research repository.
- **Nature:** Adversarial recruitment deception prompts and benchmark queries designed for LLM red-teaming.
- **Access / License:** Academic gated access; specific licensing terms not verified.
- **Role:** Retained as an isolated evaluation and red-teaming benchmark. Not for primary model training.

### Candidate 12 — Balanced Fake Job Postings - Valencian (GPLSI)
- **Author / Host:** GPLSI research group on Zenodo / HuggingFace.
- **Volume & Nature:** Translated and balanced derivative of EMSCAD in the Valencian language.
- **Role:** Rejected as out of scope for StudentShield's English/Indian recruitment focus.

---

## Cross-Dataset Overlap Warnings

The audit identified three major redundancy clusters where multiple candidates repackage the same underlying data:

```
[Family A: EMSCAD Corpus]
  ├── Candidate 1: EMSCAD (Canonical Root — KEEP)
  ├── Candidate 2: Shivam Bansal (Kaggle Mirror — MAYBE fallback)
  ├── Candidate 3: Arsh Kon (Redundant Mirror — REJECT)
  ├── Candidate 4: Generalized Deception (JSONL Derivative — MAYBE reference)
  └── Candidate 12: GPLSI Valencian (Translated Derivative — REJECT)

[Family B: 3,000-Row Synthetic Family]
  ├── Candidate 5: Khushi Yadav (Synthetic Generator — MAYBE test fixture)
  └── Candidate 6: Neeraj Kumar (Misattributed Duplicate — REJECT)

[Family C: 33-Feature Internship Family]
  ├── Candidate 7: AI Explorer (Primary Host — KEEP pending schema audit)
  └── Candidate 8: Birundha Veeramani (Exact Clone — REJECT)
```

**Risk Assessment:** Ingesting multiple members of Family A, B, or C would cause severe train/test data leakage, artificial inflation of evaluation metrics, and distortion of scam feature distributions.

---

## Preliminary Recommendation

1. **Baseline Real-World Corpus:** Prioritize Candidate 1 (EMSCAD) as the core real-world dataset. Given the canonical Aegean server status, perform thorough academic repository discovery before activating Candidate 2 (Shivam Bansal) as the fallback mirror.
2. **Student & Internship Specificity:** Retain Candidate 7 (AI Explorer) exclusively for student-targeted patterns, strictly preserving its `synthetic/mixed` data provenance flag and pruning its 33 features to the common schema.
3. **Modern Chat & Outreach Coverage:** Retain Candidate 10 (SpamShield `job_scams` slice) to represent modern SMS, email, and messaging scam vectors.
4. **Quarantine Synthetic Fixtures:** Keep Candidate 5 (Khushi Yadav) quarantined strictly for software unit tests and pipeline stress-testing.
5. **Evaluation Isolation:** Reserve Candidate 11 (Fraud-R1) for post-training safety and red-teaming evaluation only.
