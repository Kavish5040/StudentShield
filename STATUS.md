# STATUS.md — Living Project Memory

**Read `PROJECT_RULES.md` first, then this file, at the start of every session.**
Update this file at the end of every session before committing. Keep entries
short — this is a status log, not a diary.

---

## Current Phase
Phase 1 — Core (see PROJECT_RULES.md Section 3)

## What's Done
_(update as you go — one line per completed item, dated)_

- [ ] Repo scaffolded (Next.js + FastAPI + Supabase + Neo4j connections)
- [ ] GSTIN checksum validator — standalone, tested
- [ ] MCA Company Master Data imported into Supabase
- [ ] MCA name/CIN lookup function — standalone, tested
- [ ] WHOIS domain age check — standalone, tested
- [ ] Domain mismatch (email vs. website) logic — standalone, tested
- [ ] Identifier extraction/normalization (phone/email/UPI/domain) from raw text
- [ ] Neo4j schema created (Offer, Identifier nodes + CONTAINS edges)
- [ ] Clustering query — finds connected offers via shared identifiers
- [ ] Rarity-weighted scoring implemented
- [ ] OCR pipeline (Tesseract + Vision API fallback) — standalone, tested
- [ ] Nemotron integration — scam-language flagging
- [ ] Nemotron integration — plain-language risk explanation
- [ ] "Report this offer" form — writes to same graph as uploads
- [ ] Combined risk-report endpoint (integrates all of the above)
- [ ] Frontend: upload flow
- [ ] Frontend: risk report display
- [ ] Frontend: interactive graph view (react-force-graph)
- [ ] Frontend: reporting form
- [ ] Deployed: frontend (Vercel)
- [ ] Deployed: backend (Render)
- [ ] Demo GIF/video recorded for repo README

## In Progress Right Now
_(what the last session was actively working on, and where it stopped)_

- Nothing started yet.

## Known Issues / Blockers
_(anything broken, waiting on, or uncertain — so the next session doesn't
rediscover it from scratch)_

- None yet.

## Decisions Made This Project (append, don't delete)
_(any time you deviate from PROJECT_RULES.md or resolve an open question,
log it here with a date so it doesn't get re-litigated)_

- _(example)_ 2026-09-02: Confirmed MCA free-tier registry data snapshot
  date is [X] — noted in UI disclaimer per PROJECT_RULES.md Section 5.

## Next Session Should Start With
_(the single most useful sentence in this file — write it before you close)_

- Start with the GSTIN checksum validator (Person 1's track) — it has no
  dependencies on anything else and gives the fastest working result.
