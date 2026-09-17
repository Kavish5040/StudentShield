# India Evidence Acquisition Audit

## Overview
This document records the acquisition audit for the India‑specific curated evidence layer used in the StudentShield project. The evidence consists of publicly‑available reports, advisories, and press releases from Indian governmental agencies that document real‑world job‑related scams.

> **Important — scope of this evidence layer.**
> The four verified sources listed below are **curated public evidence** — official government advisories and press releases.
> They are **NOT** a real incident dataset and **NOT** proof that any individual job offer is a scam.
> They serve as authoritative corroboration that the scam categories modelled by StudentShield are real and recognised by Indian government agencies.

---

## Sources

### ✅ Verified Sources (HTTP 200 confirmed)

| # | Agency / Organization | Document Title | Publication Date | URL | Format | Status |
|---|-----------------------|----------------|------------------|-----|--------|--------|
| 1 | Indian Cyber Crime Coordination Centre (I4C) | Rise in "Fake CAPTCHA Filling Jobs" based cybercrime | 2025‑04‑08 | https://cybercrime.gov.in/Webform/theme/resources/advisories/ADVISORY%20TAU-ADV-004_Captcha%20Filling%20Fraud_08.04.2025.pdf | PDF | ✅ HTTP 200 |
| 2 | Indian Cyber Crime Coordination Centre (I4C) | Fraudsters sending Fake Job Offer SMSs to perpetrate Cybercrime | 2022‑08‑29 | https://cybercrime.gov.in/Webform/theme/resources/advisories/FraudsterssendingFakeJobOfferSMSstoperpetrateCybercrime.pdf | PDF | ✅ HTTP 200 |
| 3 | Press Information Bureau (PIB) – India Post / Postal Department | Postal Department issues advisory warning about Fake job rackets | 2023‑10‑21 | https://www.pib.gov.in/PressReleasePage.aspx?PRID=1969732&lang=2&reg=48 | HTML press release | ✅ HTTP 200 |
| 4 | Airports Authority of India (AAI) | Beware of the fraudulent job offers in the name of AAI | 2023‑11‑13 | Page: https://www.aai.aero/en/node/388945 · PDF: https://www.aai.aero/sites/default/files/press_release_news/Press-%20fraudulent%20job%20offers.pdf | HTML page + PDF | ✅ Both HTTP 200 |

**Source discovery notes:**
- **Source 2 (I4C Fake Job SMS):** The PDF URL was discovered from the official I4C Advisory index page on cybercrime.gov.in; it was not guessed or constructed manually.

---

### ❌ Unverified Entries (previously recorded — not confirmed)

The following entries appeared in earlier drafts of this document. No authoritative matching document was verified at the recorded URL. They are retained here for traceability but **must not be used as evidence records** until independently re‑verified.

| # | Agency / Organization | Previously Recorded Title | Previously Recorded Date | Previously Recorded URL | Verification Status |
|---|-----------------------|--------------------------|--------------------------|-------------------------|---------------------|
| 5 | Ministry of Labour & Employment | Scam alerts on recruitment agencies | 2024‑03‑15 | https://labour.gov.in/scam-alerts/recruitment-agencies-2024.pdf | ❌ **UNVERIFIED** — No authoritative matching document was confirmed at the recorded URL. The title, date, and URL were not substantiated against any official Ministry of Labour & Employment publication. Do not use until a real matching source is located and independently verified. |
| 6 | Ministry of External Affairs – Indian Embassies | Warning on overseas job scams targeting Indian nationals | 2022‑11‑05 | https://mea.gov.in/press-releases/overseas-job-scams.pdf | ❌ **UNVERIFIED** — No authoritative matching document was confirmed at the recorded URL. The title, date, and URL were not substantiated against any official MEA publication. Note: the general MEA overseas‑employment information page is **not** a substitute for this missing advisory and must not be recorded as one. Do not use until a real matching source is located and independently verified. |

---

## Provenance & License
All **verified** sources are official government publications released into the public domain or under a permissive government licence that allows redistribution and reuse without restriction. No proprietary or third‑party copyrighted material is included.

Unverified entries carry **no licence assertion** until the underlying documents are confirmed.

## Schema (aligned with `docs/DATASET.md`)
Each evidence record will contain the following fields:
- `date` (ISO‑8601 string)
- `agency` (string)
- `source_url` (string)
- `title` (string)
- `description` (string) – brief summary of the scam incident or advisory
- `evidence_type` (enum: `advisory`, `press_release`, `report`)
- `location` (string, optional) – e.g., city or region if mentioned
- `reference_id` (string) – generated UUID for internal tracking

## Acquisition Notes
- PDFs are the primary format; they will be downloaded and parsed with `pdfminer.six`.
- HTML press releases will be scraped using `BeautifulSoup`.
- The collection script (`scripts/collect_india_evidence.py`) implements a dry‑run mode that extracts a single record from each source for validation before bulk processing.
- All extracted records will be stored in `data/raw/india_evidence/` as line‑delimited JSON (`.jsonl`).
- Source documents have **not yet been downloaded or ingested**; this audit records only URL verification (HTTP status) results.

## Outstanding Items
- Verify that the `pdfminer` and `beautifulsoup4` dependencies are listed in `requirements.txt`.
- Confirm that the downstream pipeline (`scripts/process_india_evidence.py`, to be created later) expects JSONL input and maps it to the unified dataset schema.
- Locate and independently verify authoritative sources for the Ministry of Labour & Employment and Ministry of External Affairs entries before including them in any evidence collection run.
