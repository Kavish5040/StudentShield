# StudentShield Dataset Selection

## 1. Selection Principles

The selection of datasets for StudentShield adheres to rigorous data governance standards:
1. **Provenance & Accountability:** Every acquired dataset must have a verifiable origin, documented collection methodology, and explicit license/terms.
2. **Quality & Realism Over Raw Volume:** Ground truth training requires authentic, real-world recruitment postings. Massive unverified synthetic collections must not pollute core heuristic development.
3. **Strict Redundancy Elimination:** Exact copies, repackaged mirrors, or translations must be rejected to prevent evaluation leakage and artificial skewing of fraud metrics.
4. **Mandatory Synthetic Quarantine:** Datasets containing synthetic or LLM-augmented data must be labeled as `synthetic` or `mixed`, kept strictly segregated from real ground truth, and used solely for targeted behavioral stress-testing or evaluation.
5. **Privacy & Ethical Hygiene:** Datasets must undergo automated and manual PII scanning to ensure private individual contact details are redacted.
6. **No Individual Fraud Claims:** In accordance with StudentShield governance, datasets establish probabilistic pattern risk scoring, not definitive legal proof of fraud.

---

## 2. Final Candidate Decision Table

| ID | Candidate Name | Primary Source | Decision | Primary Rationale | Stated Data Nature |
|---|---|---|---|---|---|
| 1 | **EMSCAD** | Univ. of the Aegean | **KEEP** | Canonical peer-reviewed real-world benchmark (17,880 listings). | Real-world |
| 2 | **Real / Fake Job Posting Prediction** | Shivam Bansal (Kaggle) | **MAYBE** | Designated fallback mirror if canonical EMSCAD archive cannot be obtained. | Real-world (Mirror) |
| 3 | **Fake Job Postings** | Arsh Kon | **REJECT** | Unnecessary secondary mirror of EMSCAD; redundant. | Real-world (Duplicate) |
| 4 | **Generalized Deception Dataset** | Zenodo | **MAYBE** | Derivative multi-domain benchmark in JSONL; reference schema only. | Real-world (Derivative) |
| 5 | **Fake vs Real Job Postings (3k)** | Khushi Yadav | **MAYBE** | Small synthetic dataset; restricted to unit-testing and pipeline stress fixtures. | Synthetic |
| 6 | **Indian Job Scam Dataset** | Neeraj Kumar | **REJECT** | Exact row duplicate of Candidate 5 with misleading geographic title. | Synthetic (Duplicate) |
| 7 | **Internship Scam Detection Dataset** | AI Explorer | **KEEP** | Specialized student/internship fraud patterns (fee demands, stipends). Pending schema audit. | Synthetic / Mixed |
| 8 | **Internship Fraud Dataset** | Birundha Veeramani | **REJECT** | Exact byte-for-byte clone of Candidate 7; uncredited duplicate. | Synthetic / Mixed (Clone) |
| 9 | **Internship-Job-Scam-Dataset** | agnialf | **MAYBE** | Community scraped collection; on hold pending license and provenance checks. | Mixed (Unverified) |
| 10 | **SpamShield-Datasets (job_scams slice)** | SpamShield Project | **KEEP** | Captures modern chat, SMS, and direct outreach recruitment scam vectors. Job slice only. | Mixed (Real + Synthetic) |
| 11 | **Fraud-R1 LLM Defense Benchmark** | KAUST | **MAYBE** | Adversarial prompts for red-teaming LLM reasoning; evaluation asset only. | Synthetic Benchmark |
| 12 | **Balanced Fake Job Postings - Valencian** | GPLSI | **REJECT** | Translated derivative of EMSCAD; irrelevant language for primary scope. | Translated Derivative |

---

## 3. KEEP Candidates

### Candidate 1 — EMSCAD (University of the Aegean)
- **Decision:** **KEEP** (Primary real-world development baseline).
- **Justification:** The only peer-reviewed, manually validated corpus of real-world job postings containing both legitimate (17,014) and fraudulent (866) postings from 2012–2014. Serves as the primary ground truth for company profile, text structure, and job feature heuristics.
- **Data Nature:** `real-world`.
- **Known Constraints:** Canonical portal currently unavailable/decommissioned; requires archive investigation before fallback mirror activation. Does not include modern mobile messaging channels.

### Candidate 7 — Internship Scam Detection Dataset (AI Explorer)
- **Decision:** **KEEP** (Internship / student-targeted corpus, pending schema audit).
- **Justification:** Captures entry-level student vulnerabilities omitted by standard job boards (e.g., unpaid security deposits, registration fees, stipend anomalies, remote task fraud).
- **Data Nature:** `synthetic / mixed`.
- **Governance Mandate:** **MUST NOT** be silently represented as pure real-world ground truth. High-dimensional schema (33 fields) must be audited and pruned to StudentShield's unified schema, and every record must carry the explicit `data_type: "synthetic/mixed"` metadata flag.

### Candidate 10 — SpamShield-Datasets (`job_scams` slice)
- **Decision:** **KEEP** (`job_scams` slice only).
- **Justification:** Provides modern conversational, SMS, WhatsApp, and email outreach vectors that post-date the 2014 EMSCAD collection.
- **Data Nature:** `mixed` (real user reports + synthetic variations).
- **Governance Mandate:** Only the isolated `job_scams` subset will be acquired; general spam slices are strictly excluded. All records must retain the `mixed` nature annotation and must not be conflated with verified formal job board ground truth.

---

## 4. MAYBE Candidates

- **Candidate 2 (Shivam Bansal - Kaggle):** Retained exclusively as the approved fallback mirror for EMSCAD in the event that primary university archive channels are permanently inaccessible.
- **Candidate 4 (Zenodo Generalized Deception Dataset):** Retained as a secondary reference format for cross-checking JSONL normalization and domain boundaries. Not ingested into primary training.
- **Candidate 5 (Khushi Yadav - 3k Synthetic):** Retained strictly for pipeline stress-testing, CI/CD automated test fixtures, and extreme boundary testing. Must remain permanently quarantined from training and baseline evaluation data.
- **Candidate 9 (agnialf - GitHub):** Held under MAYBE pending formal verification of licensing, scraping provenance, and data sanitization.
- **Candidate 11 (Fraud-R1 - KAUST):** Retained as an optional post-training evaluation asset for LLM red-teaming and adversarial robustness testing under gated access terms.

---

## 5. REJECT Candidates

- **Candidate 3 (Arsh Kon):** Rejected as a redundant duplicate mirror of Candidate 1 / Candidate 2.
- **Candidate 6 (Neeraj Kumar):** Rejected as a duplicate of Candidate 5 masquerading under an Indian geographic label.
- **Candidate 8 (Birundha Veeramani):** Rejected as an uncredited clone of Candidate 7.
- **Candidate 12 (GPLSI Valencian):** Rejected as a machine-translated derivative of EMSCAD into a regional language outside StudentShield's English/Indian operational scope.

---

## 6. Overlap Families

Cross-dataset auditing identified three clear overlap clusters:

1. **Family A — EMSCAD Core (17,880 rows):**
   - Candidate 1 (Canonical Source)
   - Candidate 2 (Kaggle Mirror)
   - Candidate 3 (GitHub / Kaggle Mirror)
   - Candidate 4 (Zenodo Multi-domain JSONL Derivative)
   - Candidate 12 (GPLSI Valencian Translation)
   *Rule: Ingest only Candidate 1 (or Candidate 2 as designated fallback). All others are barred from ingestion.*

2. **Family B — 3,000-Row Synthetic Family:**
   - Candidate 5 (Khushi Yadav)
   - Candidate 6 (Neeraj Kumar)
   *Rule: Reject Candidate 6 entirely. Candidate 5 is restricted to quarantined test fixtures.*

3. **Family C — 33-Feature Internship Family:**
   - Candidate 7 (AI Explorer)
   - Candidate 8 (Birundha Veeramani)
   *Rule: Reject Candidate 8 entirely. Candidate 7 retained under synthetic/mixed quarantine.*

---

## 7. Proposed Dataset Architecture

StudentShield organizes its data ingestion into clearly segregated layers:

```
[Layer A: Core Real-World Benchmark]
  └── EMSCAD (Candidate 1 or Fallback Candidate 2)
      - Authentic formal job board listings
      - Ground truth for job text heuristics & company metadata

[Layer B: Student & Internship Niche]
  └── AI Explorer (Candidate 7)
      - Quarantined synthetic/mixed corpus
      - Student-specific fraud vectors (fees, stipends, training)

[Layer C: Modern Conversational Vectors]
  └── SpamShield job_scams slice (Candidate 10)
      - Chat, WhatsApp, SMS, and direct email recruitment lures
      - Mixed real/synthetic outreach messages

[Layer D: Quarantined Test & Stress Fixtures]
  └── Khushi Yadav (Candidate 5)
      - Isolated unit test fixtures and CI/CD validation

[Layer E: Evaluation & Red-Teaming Benchmarks]
  └── Fraud-R1 (Candidate 11) + Held-Out Real Splits
      - Adversarial evaluation and LLM safety assessment

[Layer F: Regional Evidence Layer (Future / Post-Ingestion)]
  └── Curated India-specific public advisories, PIB warnings, and MCA/GSTIN samples
      - Verification registry lookup testing
```

---

## 8. Acquisition Gate Checklist

Before any single dataset file is accepted into `data/raw/`, it must pass every step of this mandatory acquisition gate:

- [ ] **1. Official Source Availability:** Primary canonical source status checked, verified reachable, and documented.
- [ ] **2. License Verification:** License type documented (e.g., CC0, CC-BY-4.0, academic research permission); commercial/academic compatibility confirmed.
- [ ] **3. Provenance Documentation:** Authors, institutional affiliation, peer-reviewed citations, and original collection dates recorded.
- [ ] **4. SHA-256 Checksum Verification:** Checksum computed upon acquisition and permanently recorded in `docs/DATASET.md` and acquisition logs.
- [ ] **5. Row & Column Audit:** Dataset row count, expected schema attributes, null rates, and label distributions matched against stated metadata.
- [ ] **6. PII & Privacy Inspection:** Automated and manual scan performed for personal phone numbers, personal email addresses, national IDs (Aadhaar, PAN, SSN), and physical home addresses. Sensitive PII flagged for redaction.
- [ ] **7. Overlap Quarantine:** Cross-referenced against existing corpora to ensure no duplicate rows enter across overlap Families A, B, or C.
- [ ] **8. Version Consistency & Flagging:** Data category assigned (`real`, `synthetic`, `mixed`, or `curated`), semantic version stamped (e.g., `v1.0`), and storage committed immutably under `data/raw/<dataset_name>/`.

---

## 9. Preliminary Acquisition Plan

1. **Step 1: EMSCAD Canonical / Fallback Resolution**
   - Conduct investigation of academic archives and institutional repositories (author citations, Zenodo academic mirrors) to locate an authoritative copy.
   - If no canonical archive is reachable, obtain formal sign-off to activate Candidate 2 (Shivam Bansal Kaggle mirror) under the acquisition gate with full checksum logging.
2. **Step 2: AI Explorer Schema Pruning & Quarantine**
   - Audit Candidate 7’s 33 columns.
   - Design mapping into StudentShield’s unified schema.
   - Ensure the `data_type: "synthetic/mixed"` flag is embedded in all ingested records.
3. **Step 3: SpamShield `job_scams` Extraction**
   - Isolate the recruitment/job scam subset from Candidate 10.
   - Discard unrelated phishing and SMS spam records.
   - Verify CC-BY-4.0 attribution terms.
4. **Step 4: Immutability & Logging**
   - Place validated raw assets under `data/raw/` in read-only condition.
   - Record exact SHA-256 hashes, record counts, and provenance notes in `docs/DATASET.md`.
