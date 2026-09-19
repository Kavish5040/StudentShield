# StudentShield Relational Database Schema (Supabase PostgreSQL)

## 1. Overview & Architectural Role

StudentShield uses **Supabase PostgreSQL** (Free Tier) as its authoritative relational database. The relational layer manages:
- **Offer Submissions:** Ingestion metadata, extracted contact entities, and intake lifecycle status.
- **Corporate Entity Resolution:** Normalized company records and cached verification states.
- **Reference Registry:** Historical Ministry of Corporate Affairs (MCA) Company Master Data.
- **Verification Signals:** Results from offline and external checks (GSTIN Luhn mod-36 checksum, MCA registry match, WHOIS domain age, email-vs-website domain mismatch, rule-based scam language).
- **Evidence & Provenance:** Curated advisories, official press releases, and reference dataset catalogs with cryptographic checksums.
- **Risk Assessment Reports:** Structured summaries and Nemotron-generated plain-language explanations.

---

## 2. Relational (Supabase) vs. Graph (Neo4j) Boundary

A locked architectural principle in StudentShield is the strict separation between relational storage and graph intelligence:

| Concern | Database | Technology | Justification |
|---|---|---|---|
| **Transactional & Relational Records** | Supabase | PostgreSQL (ACID) | High-integrity relational storage for offer records, verification signals, report logs, and reference registries. Requires schema constraints, foreign keys, row-level security (RLS), and indexed lookups on specific identifiers. |
| **Scam Network Intelligence** | Neo4j | AuraDB (Graph) | Multi-hop relationship traversal and clustering. Connects `(:Offer)` nodes to shared `(:Identifier {type: 'phone' \| 'email' \| 'upi' \| 'domain'})` nodes. Allows variable-depth queries, identifier rarity weighting, and interactive cluster visualization (`react-force-graph`). |

> [!CAUTION]
> **Do NOT store the scam network graph in PostgreSQL.**  
> Storing multi-hop edge relationships in relational tables using recursive CTEs creates high query latency, complex graph traversals, and violates the locked dual-database architecture defined in `PROJECT_RULES.md`.

---

## 3. Table Specifications & Schema Design

### 3.1 `offers`
Stores incoming job/internship offer submissions.

```sql
CREATE TABLE offers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    input_text TEXT NOT NULL,
    source_type VARCHAR(50) NOT NULL,
    company_name VARCHAR(255),
    job_title VARCHAR(255),
    location VARCHAR(255),
    website VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(50),
    upi VARCHAR(100),
    gstin VARCHAR(20),
    fee_requested BOOLEAN DEFAULT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);
```

- **Nullable Contact Identifiers:** `phone`, `email`, `website`, `upi`, and `gstin` are intentionally nullable because authentic job solicitations and fraudulent messages frequently omit several of these fields.
- **`source_type` Constraint:** Enforces `upload_pdf`, `upload_image`, `upload_email`, `manual_text`, `report_form`, or `api_submission`.
- **`status` Constraint:** Tracks intake lifecycle: `pending`, `processing`, `completed`, or `failed`.

---

### 3.2 `companies`
Stores corporate profiles resolved across verification checks.

```sql
CREATE TABLE companies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    name VARCHAR(255) NOT NULL,
    normalized_name VARCHAR(255) NOT NULL UNIQUE,
    gstin VARCHAR(20),
    cin VARCHAR(30),
    website VARCHAR(255),
    email_domain VARCHAR(255),
    verification_status VARCHAR(50) NOT NULL DEFAULT 'unverified',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);
```

- **`normalized_name`:** Case-folded, whitespace-trimmed, punctuation-stripped identifier for consistent lookups.
- **`verification_status` Constraint:** `verified`, `unverified`, `flagged_risk`, `mismatch`, `dissolved`.  
  *(Note: Uses `flagged_risk` rather than accusatory terminology like `flagged_scam` to adhere to StudentShield's non-declarative risk indicator principles).*

---

### 3.3 `mca_companies`
Canonical reference table holding bulk Ministry of Corporate Affairs (data.gov.in) Master Data.

```sql
CREATE TABLE mca_companies (
    cin VARCHAR(30) PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    normalized_name VARCHAR(255) NOT NULL,
    status VARCHAR(50),
    registered_date DATE,
    category VARCHAR(100),
    sub_category VARCHAR(100),
    class_of_company VARCHAR(50),
    roc_code VARCHAR(50),
    last_updated TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);
```

- **Historical Snapshot Disclaimer:** Per `PROJECT_RULES.md`, MCA data is a historical registry check, not a live status API. A "no match" does not definitively prove fraud for newly registered companies.

---

### 3.4 `verification_results`
Stores modular outputs from each independent check in Phase 1.

```sql
CREATE TABLE verification_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    offer_id UUID NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    check_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL,
    score_or_signal VARCHAR(100),
    evidence TEXT,
    source VARCHAR(100) NOT NULL,
    details JSONB NOT NULL DEFAULT '{}'::jsonb
);
```

- **`check_type`:** `gstin`, `mca`, `email_domain`, `domain_age`, `whois`, `scam_language`, `upi`, `phone`, `other`.
- **`status`:** `pass`, `fail`, `warning`, `inconclusive`, `error`.
- **`score_or_signal`:** Encodes discrete findings (e.g. `valid_checksum`, `domain_age_under_30d`, `impersonated_domain`) without fabricating premature numerical scores.

---

### 3.5 `evidence`
Stores structured evidence items supporting decisions and risk explanations.

```sql
CREATE TABLE evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    offer_id UUID REFERENCES offers(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    evidence_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    source VARCHAR(100) NOT NULL,
    source_id VARCHAR(100),
    data_type VARCHAR(30) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);
```

- **Audit Preservation (`ON DELETE SET NULL`):** If an offer is purged, the underlying evidence artifacts (official advisories, domain records, pattern matches) remain in the database for historical pattern analysis.
- **Offer Linkage:** `offer_id` is nullable so general government advisories (e.g., I4C, PIB, AAI) can exist as reference evidence independently of a specific user submission.
- **`data_type` Constraint:** Enforces data provenance taxonomy: `real`, `synthetic`, `curated`, `mixed`.

---

### 3.6 `reports`
Stores synthesized risk reports delivered to the student.

```sql
CREATE TABLE reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    offer_id UUID NOT NULL REFERENCES offers(id) ON DELETE RESTRICT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    risk_level VARCHAR(30) NOT NULL,
    explanation TEXT NOT NULL,
    signals_summary JSONB NOT NULL DEFAULT '[]'::jsonb,
    cluster_summary JSONB NOT NULL DEFAULT '{}'::jsonb,
    model_name VARCHAR(100),
    model_version VARCHAR(50)
);
```

- **History Protection (`ON DELETE RESTRICT`):** An offer that has an associated generated report cannot be inadvertently deleted. This preserves the decision-support audit trail.
- **`risk_level` Constraint:** `low`, `medium`, `high`, `suspicious`, `needs_review`.
- **`cluster_summary`:** Captures Neo4j network intelligence findings (e.g. shared UPI/phone count, cluster size) for display without storing graph nodes.

---

### 3.7 `dataset_sources` & `dataset_records`
Audit registry and relational view for external/curated reference datasets.

```sql
CREATE TABLE dataset_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_key VARCHAR(100) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    source VARCHAR(255) NOT NULL,
    data_type VARCHAR(30) NOT NULL,
    version VARCHAR(50) NOT NULL DEFAULT 'v1.0',
    license VARCHAR(100),
    description TEXT,
    checksum VARCHAR(64),
    record_count INTEGER NOT NULL DEFAULT 0,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE TABLE dataset_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_source_id UUID NOT NULL REFERENCES dataset_sources(id) ON DELETE CASCADE,
    record_identifier VARCHAR(100) NOT NULL,
    text TEXT NOT NULL,
    company VARCHAR(255) NOT NULL DEFAULT '',
    email VARCHAR(255) NOT NULL DEFAULT '',
    website VARCHAR(255) NOT NULL DEFAULT '',
    phone VARCHAR(50) NOT NULL DEFAULT '',
    upi VARCHAR(100) NOT NULL DEFAULT '',
    fee_requested VARCHAR(20) NOT NULL DEFAULT '',
    label VARCHAR(50) NOT NULL,
    reason TEXT,
    risk_signals JSONB NOT NULL DEFAULT '[]'::jsonb,
    language VARCHAR(10) NOT NULL DEFAULT 'en',
    country VARCHAR(10) NOT NULL DEFAULT 'IN',
    data_type VARCHAR(30) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    CONSTRAINT uq_dataset_records_source_identifier UNIQUE (dataset_source_id, record_identifier)
);
```

- **Storage Policy:** Large raw datasets (e.g., EMSCAD 17,880 postings) remain local and Git-ignored. `dataset_records` is reserved for curated reference records (such as the 4 India evidence advisories) to preserve database size on Supabase Free Tier.

---

## 4. Key Relationships (Foreign Keys & Delete Behaviors)

```mermaid
erDiagram
    offers ||--o{ verification_results : "has checks (CASCADE)"
    offers ||--o{ evidence : "supported by (SET NULL)"
    offers ||--o{ reports : "generates (RESTRICT)"
    dataset_sources ||--o{ dataset_records : "contains (CASCADE)"
    companies ||..o{ offers : "matches"
    mca_companies ||..o{ companies : "validates"
```

1. **`verification_results.offer_id -> offers.id` (`ON DELETE CASCADE`):** Verification results are granular child sub-checks for a specific offer run. (Note: because `reports` has `RESTRICT`, completed evaluated offers are protected from accidental deletion).
2. **`evidence.offer_id -> offers.id` (`ON DELETE SET NULL`):** Decouples evidence from offer deletion; preserves evidence items in the database for historical patterns and research.
3. **`reports.offer_id -> offers.id` (`ON DELETE RESTRICT`):** Prevents deletion of any offer that has generated a student-facing report, ensuring audit history remains intact.
4. **`dataset_records.dataset_source_id -> dataset_sources.id` (`ON DELETE CASCADE`):** Records are strictly rows within a dataset source partition; deleting the parent catalog entry cleans up its child records.

---

## 5. Indexes & Query Performance

The following indexes are created to optimize critical verification and dashboard queries:

- **Offers:**
  - `idx_offers_created_at` on `offers(created_at DESC)` — Recent submissions feed
  - `idx_offers_status` on `offers(status)` — Processing queue
  - `idx_offers_gstin` on `offers(gstin)` WHERE `gstin IS NOT NULL`
  - `idx_offers_email` on `offers(email)` WHERE `email IS NOT NULL`
  - `idx_offers_phone` on `offers(phone)` WHERE `phone IS NOT NULL`
  - `idx_offers_upi` on `offers(upi)` WHERE `upi IS NOT NULL`
  - `idx_offers_website` on `offers(website)` WHERE `website IS NOT NULL`
- **Companies & MCA:**
  - `idx_companies_normalized_name` on `companies(normalized_name)`
  - `idx_companies_gstin` on `companies(gstin)` WHERE `gstin IS NOT NULL`
  - `idx_companies_cin` on `companies(cin)` WHERE `cin IS NOT NULL`
  - `idx_companies_email_domain` on `companies(email_domain)` WHERE `email_domain IS NOT NULL`
  - `idx_mca_companies_normalized_name` on `mca_companies(normalized_name)`
  - `idx_mca_companies_status` on `mca_companies(status)`
- **Verification & Reports:**
  - `idx_verification_results_offer_id` on `verification_results(offer_id)`
  - `idx_verification_results_check_type` on `verification_results(check_type)`
  - `idx_reports_offer_id` on `reports(offer_id)`
  - `idx_reports_risk_level` on `reports(risk_level)`
- **Evidence & Datasets:**
  - `idx_evidence_offer_id` on `evidence(offer_id)`
  - `idx_evidence_source_id` on `evidence(source_id)`
  - `idx_evidence_data_type` on `evidence(data_type)`
  - `idx_dataset_records_source_id` on `dataset_records(dataset_source_id)`

---

## 6. Security, RLS & Environment Configuration

- **Row Level Security (RLS) Status:**
  - **RLS Enabled:** All 8 tables have RLS enabled via `ALTER TABLE ... ENABLE ROW LEVEL SECURITY;`.
  - **Operational Tables (`offers`, `companies`, `verification_results`, `reports`):** **RLS enabled, policies not yet defined.** Direct client access via anon/authenticated roles is denied by default; access is currently reserved exclusively for the backend service role until student authentication (anonymous session vs auth user) is designed.
  - **Reference Tables (`mca_companies`, `dataset_sources`, `dataset_records`, unlinked `evidence`):** Public read-only `SELECT` policies are defined.
- **No Stored Secrets:** No API keys, database passwords, or service-role keys are committed.
- **Environment Variables:** Documented in `.env.example`:
  - `SUPABASE_URL`
  - `SUPABASE_ANON_KEY`
  - `SUPABASE_SERVICE_ROLE_KEY`
  - `DATABASE_URL`
