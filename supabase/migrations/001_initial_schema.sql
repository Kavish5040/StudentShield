-- ============================================================================
-- StudentShield: Supabase PostgreSQL Initial Relational Schema
-- Migration: 001_initial_schema.sql
-- 
-- Architecture Note:
-- Supabase/PostgreSQL is the authoritative relational source of truth for offers,
-- company verification, individual verification check results, evidence items,
-- generated reports, and dataset provenance.
-- The Scam Network graph (shared identifier nodes and cluster connections) is
-- stored in Neo4j AuraDB and MUST NOT be migrated into PostgreSQL.
-- ============================================================================

-- Ensure pgcrypto extension is enabled for UUID generation
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ----------------------------------------------------------------------------
-- 1. OFFERS
-- Stores the submitted internship/job offer being verified.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS offers (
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
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    
    CONSTRAINT chk_offers_source_type CHECK (
        source_type IN (
            'upload_pdf',
            'upload_image',
            'upload_email',
            'manual_text',
            'report_form',
            'api_submission'
        )
    ),
    CONSTRAINT chk_offers_status CHECK (
        status IN (
            'pending',
            'processing',
            'completed',
            'failed'
        )
    )
);

COMMENT ON TABLE offers IS 'Primary record for submitted job/internship offers being verified';
COMMENT ON COLUMN offers.input_text IS 'Verbatim raw text extracted from uploaded document, email, or manual entry';
COMMENT ON COLUMN offers.source_type IS 'Origin channel of the offer submission';
COMMENT ON COLUMN offers.fee_requested IS 'Explicit flag indicating whether upfront payment or registration fee was demanded';

-- ----------------------------------------------------------------------------
-- 2. COMPANIES
-- Stores normalized company information discovered or resolved during verification.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS companies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    name VARCHAR(255) NOT NULL,
    normalized_name VARCHAR(255) NOT NULL,
    gstin VARCHAR(20),
    cin VARCHAR(30),
    website VARCHAR(255),
    email_domain VARCHAR(255),
    verification_status VARCHAR(50) NOT NULL DEFAULT 'unverified',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    
    CONSTRAINT uq_companies_normalized_name UNIQUE (normalized_name),
    CONSTRAINT chk_companies_verification_status CHECK (
        verification_status IN (
            'verified',
            'unverified',
            'flagged_risk',
            'mismatch',
            'dissolved'
        )
    )
);

COMMENT ON TABLE companies IS 'Normalized corporate entities resolved during verification checks';

-- ----------------------------------------------------------------------------
-- 2b. MCA_COMPANIES (Ministry of Corporate Affairs Company Master Data)
-- Canonical reference data imported from data.gov.in bulk CSV snapshot.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mca_companies (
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

COMMENT ON TABLE mca_companies IS 'Historical corporate registry snapshot from Ministry of Corporate Affairs (data.gov.in)';

-- ----------------------------------------------------------------------------
-- 3. VERIFICATION_RESULTS
-- Stores individual, independent verification signals for an offer.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS verification_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    offer_id UUID NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    check_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL,
    score_or_signal VARCHAR(100),
    evidence TEXT,
    source VARCHAR(100) NOT NULL,
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    
    CONSTRAINT chk_verification_results_check_type CHECK (
        check_type IN (
            'gstin',
            'mca',
            'email_domain',
            'domain_age',
            'whois',
            'scam_language',
            'upi',
            'phone',
            'other'
        )
    ),
    CONSTRAINT chk_verification_results_status CHECK (
        status IN (
            'pass',
            'fail',
            'warning',
            'inconclusive',
            'error'
        )
    )
);

COMMENT ON TABLE verification_results IS 'Granular output of independent verification checks per offer';
COMMENT ON COLUMN verification_results.score_or_signal IS 'Structured signal token (e.g., valid_checksum, domain_age_under_30d) without claiming an artificial numeric score';

-- ----------------------------------------------------------------------------
-- 4. EVIDENCE
-- Stores structured evidence items supporting verification, explanation, and audits.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    offer_id UUID REFERENCES offers(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    evidence_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    source VARCHAR(100) NOT NULL,
    source_id VARCHAR(100),
    data_type VARCHAR(30) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    
    CONSTRAINT chk_evidence_data_type CHECK (
        data_type IN (
            'real',
            'synthetic',
            'curated',
            'mixed'
        )
    ),
    CONSTRAINT chk_evidence_type CHECK (
        evidence_type IN (
            'advisory',
            'press_release',
            'complaint',
            'registry_record',
            'rule_match',
            'network_cluster',
            'domain_record',
            'other'
        )
    )
);

COMMENT ON TABLE evidence IS 'Supporting evidence artifacts linked to an offer or general reference corpus';
COMMENT ON COLUMN evidence.data_type IS 'Governance category: real (historical ground truth), synthetic (generated), curated (official advisories/synthesized), mixed';

-- ----------------------------------------------------------------------------
-- 5. REPORTS
-- Stores generated risk assessment reports and plain-language explanations.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    offer_id UUID NOT NULL REFERENCES offers(id) ON DELETE RESTRICT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    risk_level VARCHAR(30) NOT NULL,
    explanation TEXT NOT NULL,
    signals_summary JSONB NOT NULL DEFAULT '[]'::jsonb,
    cluster_summary JSONB NOT NULL DEFAULT '{}'::jsonb,
    model_name VARCHAR(100),
    model_version VARCHAR(50),
    
    CONSTRAINT chk_reports_risk_level CHECK (
        risk_level IN (
            'low',
            'medium',
            'high',
            'suspicious',
            'needs_review'
        )
    )
);

COMMENT ON TABLE reports IS 'Synthesis reports combining verification signals, cluster intelligence, and plain-language explanation';

-- ----------------------------------------------------------------------------
-- 6. DATASET_SOURCES
-- Tracks imported or reference datasets and their audit provenance.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dataset_sources (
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
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    
    CONSTRAINT chk_dataset_sources_data_type CHECK (
        data_type IN (
            'real',
            'synthetic',
            'curated',
            'mixed'
        )
    )
);

COMMENT ON TABLE dataset_sources IS 'Audit registry tracking reference datasets and provenance metadata';

-- ----------------------------------------------------------------------------
-- 7. DATASET_RECORDS
-- Optional relational representation of curated/reference dataset records.
-- Raw bulk datasets remain local and Git-ignored per project policy.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dataset_records (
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
    
    CONSTRAINT uq_dataset_records_source_identifier UNIQUE (dataset_source_id, record_identifier),
    CONSTRAINT chk_dataset_records_data_type CHECK (
        data_type IN (
            'real',
            'synthetic',
            'curated',
            'mixed'
        )
    )
);

COMMENT ON TABLE dataset_records IS 'Relational storage for curated reference records (e.g. India evidence advisories)';

-- ----------------------------------------------------------------------------
-- INDEXES FOR PERFORMANCE AND LOOKUPS
-- ----------------------------------------------------------------------------

-- Offers indexes
CREATE INDEX IF NOT EXISTS idx_offers_created_at ON offers(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_offers_status ON offers(status);
CREATE INDEX IF NOT EXISTS idx_offers_gstin ON offers(gstin) WHERE gstin IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_offers_email ON offers(email) WHERE email IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_offers_phone ON offers(phone) WHERE phone IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_offers_upi ON offers(upi) WHERE upi IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_offers_website ON offers(website) WHERE website IS NOT NULL;

-- Companies indexes
CREATE INDEX IF NOT EXISTS idx_companies_normalized_name ON companies(normalized_name);
CREATE INDEX IF NOT EXISTS idx_companies_gstin ON companies(gstin) WHERE gstin IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_companies_cin ON companies(cin) WHERE cin IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_companies_email_domain ON companies(email_domain) WHERE email_domain IS NOT NULL;

-- MCA Companies reference indexes
CREATE INDEX IF NOT EXISTS idx_mca_companies_normalized_name ON mca_companies(normalized_name);
CREATE INDEX IF NOT EXISTS idx_mca_companies_status ON mca_companies(status);

-- Verification results indexes
CREATE INDEX IF NOT EXISTS idx_verification_results_offer_id ON verification_results(offer_id);
CREATE INDEX IF NOT EXISTS idx_verification_results_check_type ON verification_results(check_type);
CREATE INDEX IF NOT EXISTS idx_verification_results_status ON verification_results(status);

-- Evidence indexes
CREATE INDEX IF NOT EXISTS idx_evidence_offer_id ON evidence(offer_id) WHERE offer_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_evidence_source_id ON evidence(source_id) WHERE source_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_evidence_data_type ON evidence(data_type);

-- Reports indexes
CREATE INDEX IF NOT EXISTS idx_reports_offer_id ON reports(offer_id);
CREATE INDEX IF NOT EXISTS idx_reports_risk_level ON reports(risk_level);

-- Dataset records indexes
CREATE INDEX IF NOT EXISTS idx_dataset_records_source_id ON dataset_records(dataset_source_id);
CREATE INDEX IF NOT EXISTS idx_dataset_records_identifier ON dataset_records(record_identifier);
CREATE INDEX IF NOT EXISTS idx_dataset_records_data_type ON dataset_records(data_type);

-- ----------------------------------------------------------------------------
-- ROW LEVEL SECURITY (RLS) STATUS
-- ----------------------------------------------------------------------------
-- RLS is enabled across all 8 tables to protect student submissions and enforce access boundaries.
--
-- Security Status:
-- 1. Operational tables (offers, companies, verification_results, reports):
--    RLS enabled, policies not yet defined.
--    In PostgreSQL, this denies all direct client access by default; access is restricted
--    exclusively to backend processes using the Supabase service_role key until the student
--    authentication and reporting authorization model is formally specified.
-- 2. Reference tables (mca_companies, dataset_sources, dataset_records, global evidence):
--    Public read-only SELECT policies are provisioned below for reference lookups.

ALTER TABLE offers ENABLE ROW LEVEL SECURITY;
ALTER TABLE companies ENABLE ROW LEVEL SECURITY;
ALTER TABLE mca_companies ENABLE ROW LEVEL SECURITY;
ALTER TABLE verification_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE dataset_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE dataset_records ENABLE ROW LEVEL SECURITY;

-- Reference data read-only policies:
CREATE POLICY "Public read-only access on mca_companies" ON mca_companies FOR SELECT TO anon, authenticated USING (true);
CREATE POLICY "Public read-only access on dataset_sources" ON dataset_sources FOR SELECT TO anon, authenticated USING (true);
CREATE POLICY "Public read-only access on dataset_records" ON dataset_records FOR SELECT TO anon, authenticated USING (true);
CREATE POLICY "Public read-only access on curated evidence" ON evidence FOR SELECT TO anon, authenticated USING (offer_id IS NULL);
