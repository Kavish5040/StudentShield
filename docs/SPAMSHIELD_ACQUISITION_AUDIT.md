# SpamShield-Datasets (`job_scams` Slice) Acquisition Audit

## 1. Source & Repository Identification

- **Project / Host:** Hugging Face Hub
- **Author / Organization:** Arjun M. (`M-Arjun` on Hugging Face / `Arjun-M` on GitHub)
- **Authoritative Dataset Repository:** [`https://huggingface.co/datasets/M-Arjun/SpamShield-Datasets`](https://huggingface.co/datasets/M-Arjun/SpamShield-Datasets)
- **Associated Model Repository:** [`https://huggingface.co/M-Arjun/SpamShield`](https://huggingface.co/M-Arjun/SpamShield)
- **Associated Demo Space:** [`https://huggingface.co/spaces/M-Arjun/SpamShield-Demo`](https://huggingface.co/spaces/M-Arjun/SpamShield-Demo)
- **Target Slice:** `job_scams` threat category subset (within English & multilingual partitions)
- **Secondary / Mirror Attempt:** [`https://huggingface.co/datasets/AbhinavMaurya/SpamShield-Datasets`](https://huggingface.co/datasets/AbhinavMaurya/SpamShield-Datasets)
  - *Finding:* Created by user `AbhinavMaurya` as a metadata card mirror. Contains only `.gitattributes` and `README.md` (no data files; Hugging Face API reports `EmptyDatasetError`).
- **Version / Release Information:**
  - Model family version: `v0.4` and `v0.4-lite` (ONNX Runtime inference models)
  - Dataset split: `train` split containing 149,359 examples in card metadata; ~158,635 examples documented across multi-lingual partitions in model documentation.

---

## 2. License Verification

- **Authoritative Dataset License:** **Creative Commons Attribution 4.0 International (CC-BY-4.0)**
- **Verification Evidence (Authoritative Source):**
  1. Hugging Face Dataset Card metadata for `M-Arjun/SpamShield-Datasets`:
     ```yaml
     license: cc-by-4.0
     ```
  2. Model repository documentation (`M-Arjun/SpamShield` README line 470):
     > *"## Dataset License"*
     > *"Training Datasets: Creative Commons Attribution 4.0 International (CC-BY-4.0)"*
     > *"When using datasets:*
     > *- Attribute original dataset creators*
     > *- Include license notice in distributed works*
     > *- May use for commercial purposes*
     > *- May modify and adapt"*
- **Distinction with Prior Claims:**
  - `docs/DATASET_CANDIDATES.md` listed `Open / Academic` in its summary table and `CC-BY-4.0` in its detailed audit.
  - The CC-BY-4.0 license is verified and confirmed from the source repository metadata.
- **License Confidence:** **High** (explicitly declared across both dataset card metadata and parent model documentation).

---

## 3. Provenance & Nature of Data

### 3.1 Verified Facts from Source Documentation
The training corpus combines **curated open-source benchmark datasets** (~60–65%) with **extensive synthetic augmentation** (~35–40%):

1. **Curated Open-Source Academic & Benchmark Components:**
   - **Carnegie Mellon University:** Enron Email Corpus (workplace email baseline).
   - **University of Colorado Boulder:** OLID (Offensive Language Identification Dataset).
   - **UCI Machine Learning Repository:** SMS Spam Collection Dataset.
   - Community-contributed multilingual chat corpora.
2. **Synthetic Data Augmentation (~35–40%):**
   - Implemented to balance representation across 6 threat categories and mitigate privacy risks.
   - Techniques: Contextual LLM generation based on observed tactics, paraphrasing, back-translation, and adversarial character manipulations (leetspeak, unicode/Cyrillic homoglyphs).
   - **Job Scam Specific Synthesis:**
     - Simulates task-based payment scams, fake remote freelance offers, upfront deposit-based hiring, and get-rich-quick employment lures.
3. **Data Nature Classification:** **`mixed`** (Curated Real Outreach + Synthetic Augmentation).

---

## 4. Dataset Content & Schema Profile

### 4.1 Schema Definition
According to the verified dataset card and Hugging Face feature specification:
```json
{
  "text": "Earn $5000/week from home. No experience needed. Contact via Telegram: @workfromhome",
  "label": 1,
  "category": "job_scams",
  "language": "en"
}
```

| Field Name | Type | Allowed Values / Semantics |
|---|---|---|
| `text` | string | Normalized message content (SMS, Telegram, WhatsApp, email) |
| `label` | class_label / integer | `0` = Ham (legitimate), `1` = Spam |
| `category` | string | Threat category: `job_scams` (or `job_scam`), `phishing`, `crypto`, `adult`, `marketing`, `giveaway`, `ham` |
| `language` | string | ISO 639-1 language code (e.g., `en`, `hi`, `de`, `es`, `ar`, etc.) |

### 4.2 Size & Representation
- **Full Dataset Volume:** 149,359 to 158,635 messages across 23 languages.
  - English: ~119,105 messages
  - Hinglish: ~2,385 messages
  - Other multilingual: ~37,000 messages (Spanish, Chinese, Arabic, German, Russian, French)
- **`job_scams` Slice Scope:**
  - Modern messaging vectors: Captures direct unsolicited outreach on mobile channels (SMS, WhatsApp, Telegram, direct email lures) that post-date classical web job board postings.
  - Represents recruitment fraud tactics including: fake remote tasks, deposit requirements, commission fraud, and Telegram recruiter handles.

---

## 5. Relationship & Overlap with Acquired Datasets

| Dimension | EMSCAD (Candidate 1) | AI Explorer (Candidate 7) | SpamShield `job_scams` (Candidate 10) |
|---|---|---|---|
| **Medium / Channel** | Formal web job board postings (Workable, 2012–2014) | Tabular behavioral features (Synthetic simulation) | Modern direct messages (SMS, WhatsApp, Telegram, Chat, Email) |
| **Data Nature** | `real-world` (Ground truth) | `synthetic` (Tabular simulation) | `mixed` (Curated real messages + synthetic augmentation) |
| **Schema** | 18 job board attributes (title, company profile, description, etc.) | 33 numerical/categorical features (scores, fee amounts) | 4 conversational attributes (`text`, `label`, `category`, `language`) |
| **Text Structure** | Long-form multi-paragraph postings | None (No free-text descriptions) | Short conversational messages / lure texts |
| **Overlap Risk** | **None** (Disjoint sources, different platforms, different eras) | **None** (Disjoint structure and generation pipeline) | **None** |

---

## 6. Acquisition Gate Evaluation & Blocker Status

### Gate Checklist:
- [x] **1. Authoritative Source Located:** `M-Arjun/SpamShield-Datasets` on Hugging Face.
- [x] **2. License Verified:** CC-BY-4.0 explicitly documented.
- [x] **3. Provenance Understood:** `mixed` (Curated open-source + 35–40% synthetic augmentation).
- [ ] **4. Publicly Accessible Without Authentication:** **FAILED (GATED ACCESS BLOCKER)**

### Blocker Details:
- **Gated Repository Status:**
  - The repository `M-Arjun/SpamShield-Datasets` is marked as **gated** (`"config": { "gated": true }`).
  - Direct unauthenticated HTTP requests to raw data files (JSONL / Parquet) or via the Hugging Face Dataset Server return:
    ```json
    HTTP 401 Unauthorized
    {"error": "The dataset does not exist, or is not accessible without authentication (private or gated). Please check the spelling of the dataset name or retry with authentication."}
    ```
- **Secondary Mirror Status:**
  - `AbhinavMaurya/SpamShield-Datasets` is public, but contains zero data files (`EmptyDatasetError`).
- **Local Environment Status:**
  - No Hugging Face authentication token (`HF_TOKEN` or `~/.cache/huggingface/token`) is configured in the current environment.

### Policy Compliance:
In accordance with the directive:
> *"If and ONLY if source is publicly accessible, acquisition is permitted, license is verified or sufficiently documented, provenance is understood, then download the `job_scams` slice... If any acquisition gate item cannot be verified, STOP and report it rather than guessing."*

**The raw data file download cannot be completed anonymously without gated access sign-off.**
No mock data has been generated, no files have been fabricated, and the directory `data/raw/spamshield/` has not been populated.

---

## 7. Resolution / Unblocking Steps

To acquire and download the `job_scams` slice:
1. **User Action:** Log in to Hugging Face and accept the access terms on the dataset page:
   [https://huggingface.co/datasets/M-Arjun/SpamShield-Datasets](https://huggingface.co/datasets/M-Arjun/SpamShield-Datasets)
2. **Token Configuration:** Provide a read-scoped Hugging Face User Access Token via environment variable:
   ```powershell
   $env:HF_TOKEN = "<your_huggingface_read_token>"
   ```
3. **Execution:** Once the token is supplied, an automated download script can pull `combined.parquet` or the English JSONL files, filter records where `category == "job_scams"`, and store the untouched raw slice in `data/raw/spamshield/`.

---

## 8. Usage Approvals & Restrictions

- **Processing Status:** **PENDING UNBLOCKING** (Awaiting Hugging Face authenticated access).
- **Development & Evaluation Use (Post-Acquisition):**
  - Permitted for training and testing conversational message classifiers.
  - **Mandatory Flag:** Must be ingested with `data_type: "mixed"` and `source: "spamshield"`.
  - **Quarantine Rule:** Must not be combined into the EMSCAD formal job board evaluation split; must be maintained as a separate conversational evaluation partition.
- **Runtime / Commercial Use:**
  - Permitted under **CC-BY-4.0** with appropriate attribution to Arjun M. / SpamShield Project.
