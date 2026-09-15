# StudentShield — Project Rules & Context

**How to use this file (read this part first):**
AI coding agents (Antigravity, Claude Code, etc.) do not remember previous sessions.
Every time any of the three of you start a new session, do this:

1. Paste the full contents of this file into the agent's first message.
2. Then paste the full contents of `STATUS.md` (in this repo root) — it holds
   what's already built and what's next.
3. At the **end** of every session, tell the agent: *"Update STATUS.md with what
   we built this session and what's next."* Commit that update before you close
   the session. If you skip this step, the next session starts blind.

This file rarely changes. `STATUS.md` changes constantly — treat it as the
project's short-term memory, and this file as its long-term memory.

---

## 1. What We're Building

**StudentShield** — a decision-support web app that helps students verify
internship/job offers before responding. It combines four independent
verification signals plus a shared-identifier network graph into one risk
report per offer. It does **not** declare an offer real or fake — it flags a
risk level with reasons, and the student makes the final call.

**Signature feature:** Scam Network Intelligence — offers are linked by
shared real-world identifiers (phone, email, UPI ID, domain) into a graph.
A new offer sharing an identifier with prior flagged offers is surfaced as
part of a cluster, not scored in isolation.

**Course context:** BACSE291 Innovative Design Project, VIT Chennai.
Team: Kavish, Divyanshu, Rajashree.

---

## 2. Locked Tech Stack — do not substitute without discussion

| Layer | Choice |
|---|---|
| Frontend | Next.js (TypeScript) + Tailwind + shadcn/ui |
| Backend | FastAPI (Python) |
| Relational DB | Supabase (Postgres, free tier) |
| Graph DB | Neo4j AuraDB (free tier) |
| Graph visualization | react-force-graph |
| OCR | Tesseract (primary), Google Vision API (fallback) |
| Phone parsing | `phonenumbers` (Python) |
| Domain lookup | `python-whois` |
| LLM | NVIDIA Nemotron 3 Nano (free, via build.nvidia.com or OpenRouter) |
| Registry data | MCA Company Master Data (data.gov.in, bulk CSV, imported to Supabase) |
| Hosting | Vercel (frontend), Render free tier (backend) |

**Rule for agents:** if a task seems to need a library or service not listed
here, stop and ask the human instead of silently picking one.

---

## 3. Feature Scope — Phase 1 is the only committed scope

### Phase 1 — Core (build this; nothing else until this works end-to-end)
1. Offer intake: upload email / PDF / screenshot → OCR → raw text + extracted fields
2. GSTIN checksum validation (offline, Luhn mod-36 — see `docs/gstin-algorithm.md`)
3. MCA registry cross-check (name/CIN match against imported Company Master Data)
4. Sender/domain authenticity check (email-vs-website domain mismatch, WHOIS domain age)
5. Rule-based scam-language flagging
6. **Identifier extraction + Neo4j graph storage** (phone/email/UPI/domain → nodes, offer → node, edges between them)
7. **Cluster lookup**: on new offer, find connected prior offers via shared identifiers; weight confidence by identifier rarity (a shared personal UPI/phone is strong evidence; a shared `@gmail.com` is not)
8. "Report this offer" form — feeds the same graph as uploads do
9. Combined risk report: verification results + cluster match + LLM-generated plain-language explanation
10. Interactive graph view on the frontend (react-force-graph) showing the current offer's connections, if any

### Phase 2 — Stretch (do not start until every Phase 1 item above is done and demoable)
- LLM-based website content analysis
- External digital footprint check (LinkedIn/reviews presence)
- Logo reverse-image cross-check
- Semantic similarity matching for reworded scam text

**Rule for agents:** if asked to build something from Phase 2 while Phase 1
items are incomplete, flag that explicitly before proceeding.

---

## 4. Data Model (reference — keep in sync with actual schema files)

**Supabase (Postgres) tables:**
- `offers(id, raw_text, claimed_company, submitted_at, source_type)`
- `mca_companies(cin, company_name, status, registered_date, last_updated)`

**Neo4j graph:**
- Nodes: `(:Offer {id, submitted_at})`, `(:Identifier {type, normalized_value})`
  where `type` is one of `phone | email | upi | domain`
- Relationship: `(:Offer)-[:CONTAINS]->(:Identifier)`
- Cluster query pattern: given a new offer's identifiers, find all other
  `Offer` nodes connected via a shared `Identifier` node, excluding
  low-signal identifier types (generic email/payment providers — maintain an
  exclusion/rarity list, do not treat all shared identifiers as equal evidence)

---

## 5. Non-Negotiable Constraints

- **No ML training for the network-matching logic.** It is exact identifier
  matching + graph traversal (deterministic), not a trained classifier. ML/LLM
  usage is limited to the scam-language detection and explanation-generation
  features only.
- **Never present a cluster match as a public accusation.** Identifiers must
  be partially masked in any UI shown outside the verifying student's own
  report. This is a signal for review, not a verdict.
- **MCA data is a historical registration check, not a live status check.**
  The UI must state the data's last-updated date and note that a "no match"
  does not rule out a company registered after that date.
- **Do not add course-fraud detection, resume scoring, or any feature outside
  Section 3 without updating this file first.** Scope creep is the biggest
  risk to finishing on time.

---

## 6. Work Ownership (so agents know whose lane they're in)

- **Person 1 (Verification):** GSTIN check, MCA ingestion/lookup, WHOIS/domain
  mismatch — lives in `backend/verification/`
- **Person 2 (Graph):** Neo4j schema, identifier extraction/normalization,
  clustering + scoring — lives in `backend/graph/`
- **Person 3 (Frontend/AI):** Next.js app, OCR pipeline wiring, Nemotron
  integration — lives in `frontend/` and `backend/ai/`

**Rule for agents:** stay inside the relevant folder for the session's stated
owner unless explicitly told this is an integration session.

---

## 7. Session Checklist (paste-ready for the human to follow)

- [ ] Pasted this file + `STATUS.md` at session start
- [ ] Confirmed with the agent which Phase 1 item is being worked on
- [ ] Tested the function/component standalone before wiring into the rest
- [ ] Committed working code before ending the session
- [ ] Asked the agent to update `STATUS.md` before closing
