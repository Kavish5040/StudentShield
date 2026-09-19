# StudentShield Backend — Technical Reference

> **Build status:** Initial ~30% review implementation.
> Two Phase 1 checks are live. Seven Phase 1 checks are explicitly pending.
> No final scam verdict is produced by this API.

---

## 1. Entry Point

**File:** [`backend/main.py`](../backend/main.py)

**Run locally (from repo root):**
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Interactive docs (auto-generated):**
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

**Framework:** FastAPI 0.111+ / Python 3.11+

---

## 2. Directory Structure

```
backend/
├── __init__.py
├── main.py                        ← FastAPI app, routes
├── schemas.py                     ← Pydantic request/response models
└── verification/
    ├── __init__.py
    ├── fee_detection.py           ← Fee/payment scam signal detector
    ├── gstin.py                   ← GSTIN normalization + offline validation
    └── service.py                 ← Orchestrates all checks for /api/verify

tests/
└── test_backend.py                ← Pytest test suite (60+ test cases)
```

---

## 3. Endpoints

### `GET /health`

Liveness check. Returns `{"status": "ok"}` with HTTP 200.

Used by Render health monitoring and the Next.js frontend to confirm the
backend is reachable.

**Response:**
```json
{"status": "ok"}
```

---

### `POST /api/verify`

Runs available verification checks against the submitted offer data.

**All request fields are optional.** Provide whichever identifiers are
present in the offer you are evaluating.

#### Request Schema

```json
{
  "input_text":   "string | null",
  "company_name": "string | null",
  "website":      "string | null",
  "email":        "string | null",
  "phone":        "string | null",
  "upi":          "string | null",
  "gstin":        "string | null"
}
```

| Field | Type | Description |
|---|---|---|
| `input_text` | `string \| null` | Raw offer text (email body, PDF content, manual paste). **Required for fee signal detection.** |
| `company_name` | `string \| null` | Claimed company/organisation name |
| `website` | `string \| null` | URL mentioned in the offer |
| `email` | `string \| null` | Sender or contact email address |
| `phone` | `string \| null` | Phone number from the offer |
| `upi` | `string \| null` | UPI VPA (Virtual Payment Address) |
| `gstin` | `string \| null` | GSTIN claimed by the offering company |

#### Response Schema

```json
{
  "request": {
    "input_text_length": 247,
    "input_text_preview": "...",
    "company_name": "...",
    "gstin": "..."
  },
  "checks": [
    {
      "check_type": "fee_payment_signal",
      "status": "warning",
      "score_or_signal": "fee_requested",
      "evidence": "...",
      "source": "offer_text",
      "details": { ... }
    },
    ...
  ],
  "summary": {
    "signals_detected": 1,
    "checks_run": 2,
    "checks_not_implemented": 7,
    "note": "..."
  }
}
```

The `checks` array **always** contains an entry for every Phase 1 check —
both implemented results and explicit `not_implemented` stubs.

> [!IMPORTANT]
> **No final verdict is returned.** StudentShield surfaces risk signals.
> The student makes the final decision (see `PROJECT_RULES.md §5`).

---

## 4. Check Result Schema

Each element of `checks` mirrors a row in the Supabase
`verification_results` table (`supabase/migrations/001_initial_schema.sql`).

| Field | Type | Values |
|---|---|---|
| `check_type` | string | `fee_payment_signal`, `gstin`, `mca`, `email_domain`, `domain_age`, `scam_language`, `phone`, `upi`, `graph_cluster` |
| `status` | string | `pass`, `fail`, `warning`, `inconclusive`, `error`, `not_implemented` |
| `score_or_signal` | string | Discrete signal code — never a fabricated probability |
| `evidence` | string | Human-readable explanation of the finding |
| `source` | string | Where the evidence came from (`offer_text`, `offline_validation`, `not_implemented`) |
| `details` | object | Structured supplementary data (matched rules, check digit, etc.) |

---

## 5. Implemented Checks

### ✅ `fee_payment_signal` — Fee/Payment Scam Signal Detection

**Module:** [`backend/verification/fee_detection.py`](../backend/verification/fee_detection.py)

**Approach:** Deterministic rule-based scan of `input_text`. 19 rules
covering patterns documented in I4C advisories and EMSCAD research.

**Signal categories covered:**

| Rule Group | Examples |
|---|---|
| Direct fee demands | registration fee, application fee, processing fee, training fee, security deposit, kit/uniform fee |
| Payment before joining | "pay before joining", "pay before interview" |
| UPI / digital payment | UPI payment instructions, VPA addresses (@paytm, @ybl, etc.) |
| Urgency / pressure | "limited seats", "act now", "last date", "deadline" |
| Advance payment abuse | "advance payment", salary advance with deduction clause |
| Payment-to-confirm | "pay to confirm your seat/position" |

**Output signals:**

| `score_or_signal` | `status` | Meaning |
|---|---|---|
| `fee_requested` | `warning` | One or more fee/payment signals found |
| `no_fee_signal` | `pass` | No fee language detected in the text |
| `insufficient_text` | `warning` | Text too short or absent to analyse |

> [!NOTE]
> A `warning` result is a **risk signal, not a verdict**. The `evidence`
> field always includes a disclaimer to this effect.

---

### ✅ `gstin` — GSTIN Offline Validation

**Module:** [`backend/verification/gstin.py`](../backend/verification/gstin.py)

**Approach:** Three-stage offline validation.

1. **Normalization:** Strip whitespace/hyphens, uppercase.
2. **Format validation:** Regex against the official 15-character GSTIN
   structure (2-digit state + 10-char PAN + entity number + Z + check digit).
3. **Checksum validation:** Luhn mod-36 algorithm over the 36-character set
   (0–9 + A–Z), as published by GSTN.

**Output signals:**

| `score_or_signal` | `status` | Meaning |
|---|---|---|
| `valid_checksum` | `pass` | Format valid + checksum passes |
| `invalid_checksum` | `fail` | Format valid, but check digit mismatch |
| `invalid_format` | `fail` | Does not match official GSTIN regex |
| `missing_gstin` | `warning` | No GSTIN provided in request |

> [!IMPORTANT]
> **Registry lookup is NOT_IMPLEMENTED.** Even a passing GSTIN result does
> not confirm the company's existence or active GST registration — it only
> confirms the number is mathematically well-formed. The `details` field
> always contains `"registry_lookup": "NOT_IMPLEMENTED"`.

---

## 6. Checks NOT YET Implemented

These are listed as explicit `not_implemented` entries in every response.

| `check_type` | Description | Dependency |
|---|---|---|
| `mca` | MCA Company Master Data registry lookup | MCA bulk CSV import into Supabase |
| `email_domain` | Email-vs-website domain mismatch check | Both `email` + `website` fields |
| `domain_age` | WHOIS domain age check | `python-whois` integration |
| `scam_language` | Nemotron LLM scam-language flagging | NVIDIA Nemotron API |
| `phone` | Phone number parsing / carrier lookup | `phonenumbers` library |
| `upi` | UPI VPA format + known-fraudulent list | UPI reference data |
| `graph_cluster` | Neo4j Scam Network Intelligence — shared-identifier cluster lookup | Neo4j AuraDB integration |

---

## 7. Relationship to Supabase Schema

The `CheckResult` schema is deliberately aligned to the
`verification_results` table columns:

| API field | DB column |
|---|---|
| `check_type` | `check_type VARCHAR(50)` |
| `status` | `status VARCHAR(50)` |
| `score_or_signal` | `score_or_signal VARCHAR(100)` |
| `evidence` | `evidence TEXT` |
| `source` | `source VARCHAR(100)` |
| `details` | `details JSONB` |

**Persistence is not yet implemented** — check results are currently returned
in the response but not written to Supabase. Persistence (writing an offer
row and its verification_results rows) is a Phase 1 pending task.

The `offers` table columns (`input_text`, `company_name`, `website`, `email`,
`phone`, `upi`, `gstin`) map directly to the `VerifyRequest` fields.

---

## 8. Running Tests

```bash
# From repo root (with virtualenv active)
pytest tests/test_backend.py -v
```

Test groups:
- **Group A** — API endpoint tests (health, verify, structure invariants)
- **Group B** — Fee/payment detection (known-fee, benign, edge cases)
- **Group C** — GSTIN validation (valid, invalid checksum, invalid format, missing)

---

## 9. Environment Variables

No environment variables are required to run this ~30% review build.

For future phases (Supabase persistence, Nemotron, Neo4j), the following
will be needed (documented in `.env.example`):

| Variable | Used by |
|---|---|
| `SUPABASE_URL` | Supabase client |
| `SUPABASE_ANON_KEY` | Supabase client |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase server-side writes |
| `DATABASE_URL` | Direct Postgres (migrations) |
| `NVIDIA_API_KEY` | Nemotron LLM (future) |
| `NEO4J_URI` | Neo4j AuraDB (future) |
| `NEO4J_USERNAME` | Neo4j AuraDB (future) |
| `NEO4J_PASSWORD` | Neo4j AuraDB (future) |

---

## 10. Deployment (Future)

Per `PROJECT_RULES.md §2`:
- **Backend hosting:** Render free tier
- **Start command:** `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`

Deployment is out of scope for this review build.
