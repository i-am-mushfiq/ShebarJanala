# Nagorik Sathi (Shebar Janala / AccessAI): Onboarding Report

**Prepared:** 2026-11-01 · **Repository state:** branch `feat/jev-semantic-evidence` at `c32b1bb`, with a large uncommitted working tree (see §8) · **Method:** documents read and checked against source code; tests, evaluations, demos and probes run locally against a copy of a local database with all API keys removed (§15).

**Evidence labels used throughout**

| Label | Meaning |
|---|---|
| **Verified** | Confirmed directly in source, by running it, or from an artifact inspected in this pass |
| **Documented** | Stated in project documents but not independently checked in this pass |
| **Inferred** | A reasonable reading of partial evidence |
| **Unknown** | Not enough evidence to conclude |

---

## 1. Executive Summary

**What it is.** Nagorik Sathi (নাগরিক সাথী, "citizen's companion") is a bilingual Bangla/English web application for Bangladesh. A citizen describes what has happened in their life in their own words ("my husband died, I have three children, my income is very low"). The system works out which government and NGO support programmes might apply, decides eligibility with a deterministic rule engine, and explains the result with its reasons, its sources, what is still unknown, and a next step. A second layer, the civic-accountability layer, adds:

- union-level budget transparency;
- citizen issue reporting;
- beneficiary and disbursement records anchored in a hash chain;
- oversight portals for local officials, donors and the public;
- a USSD channel for feature phones.

**Whom it serves.** Mainly low-literacy, rural citizens with cheap Android phones and poor connectivity who do not know which programme, ministry or office applies to them: widows, the elderly, people with disabilities, students, farmers, job seekers. It is also meant for the intermediaries who help them (Union Digital Centre operators, NGO caseworkers) and the institutions that own programmes and local budgets.

**The core idea.** *AI understands language; rules decide eligibility; sources establish truth; humans own accountability.* Language models interpret the citizen and may write the explanation. They never decide eligibility. A pure, versioned rule engine with explicit `unknown` handling decides. Model prose reaches the citizen only after passing a set of checks, and otherwise a deterministic template is shown. The project is unusually honest: everything simulated, unverified or not yet set up is labelled at the point of use.

**Current state.** A broad, working prototype: about 48,000 lines of TypeScript, 47 database tables, 40 pages, 60 API route files and 949 automated tests (945 passing; the 4 failures come from one test file that lags the code). It is deployed on Cloudflare Workers. It was built for the **Blockchain & AI Olympiad Bangladesh (BCOLBD) 2026, AI category**. Its preliminary whitepaper reached the final round (Documented); the final outcome is **Unknown**. The deterministic core is solid and reproducible. The weak points are mostly outside the code:

- **The knowledge base is unverified.** All 42 programmes are authored sample data and none is marked verified.
- **No real-world validation.** There has been no user research and no field pilot of this product, and every benchmark is synthetic and labelled by one person.
- **Several verified defects in the working tree.** The local quick start is broken (it returns 500 errors), an evaluation can no longer be reproduced on the current tree, and production-safety checks are never called (§8).
- **The pitch keeps moving.** The story has changed from "benefits plus accountability" to "safe civic AI", and the name has changed three times.

---

## 2. The Big Picture

### 2.1 The underlying problem

Bangladesh runs dozens of social-protection, education, health, livelihood and legal-aid programmes through different ministries, departments and NGOs. Each has its own eligibility conditions, documents and office. Citizens think in life events ("my husband died"); the administration is organised by programme name and institution. The project's documents call the gap a chain: **Discover → Understand → Decide → Act → Trust and remedy**. Any link can fail ([final whitepaper](<[Misc]/docs/Shebar_Janala_BCOLBD_2026_Final_Whitepaper.md>) §01; PRD v3.0 §2–3).

**Why it matters.** Benefits a person is entitled to go unclaimed. People lose days travelling between offices ("the cost isn't paperwork, it's a lost day in the wrong queue": Aug 2026 pitch deck, slide 4). Trust in the state erodes. The project also names a newer risk: a general-purpose chatbot will confidently invent a threshold or a programme, and for a widow's allowance a confident wrong answer is a real harm (deck slide 6; Q&A playbook).

**How it is addressed today** (Documented in the whitepaper §02; not researched in this pass):

| Channel | What it does |
|---|---|
| myGov | One-stop service access and applications |
| National Helpline 333 | Voice information and grievances |
| Union Digital Centres (UDCs) | Assisted access through human operators |
| Ministry portals | Authoritative information for each programme |
| General-purpose AI | Flexible conversation, but unconstrained |

The project's claim: search works only when you know what to search for, and chat works only when the answer can tolerate uncertainty. Benefit eligibility meets neither condition.

**Who experiences it.** Directly: citizens in hardship, especially rural, low-literacy, female-headed, elderly and disabled people, and people who only have feature phones. Indirectly: frontline intermediaries (UDC operators, caseworkers, Union Parishad staff) who answer the same questions by hand, and programme owners whose programmes are under-used or mis-targeted.

**If it stays unsolved.** Exclusion errors persist, wasted trips continue, and people turn to unreliable advice from neighbours, brokers or chatbots.

**Assumptions the project makes** (Inferred from design choices and Documented in the PRD and design system):

1. The main bottleneck is *discovery and understanding*, not the application process or eligibility itself. This is untested; the July 2026 PRD review warned about it ([AccessAI-PRD-Review.md](<[Misc]/docs/product/AccessAI-PRD-Review.md>) finding 2), and no interviews have been done since.
2. Users have at least a basic smartphone and a 2G/3G connection, or use USSD through an aggregator.
3. Programme rules can be encoded as structured, mostly binary conditions.
4. An accountable institution will own and verify the content.
5. Users can and will confirm extracted facts with taps.
6. Phone number plus OTP is an acceptable identity.

### 2.2 Product vision and theory of impact

**Ultimate goal** (Documented): every citizen, whatever their education, location, language or digital literacy, can move safely from "this is what happened to me" to "these services may matter, this is why, this is what is known, this is what remains uncertain, and this is what to do next" ([final whitepaper](<[Misc]/docs/Shebar_Janala_BCOLBD_2026_Final_Whitepaper.md>) §31). The civic layer extends this to "and I can see where the money went, and complain where it counts" (Aug deck slides 8, 20).

**Theory of change** (whitepaper §22):

> verified content + structured rules + accessible language input → relevant retrieval + visible uncertainty + a rule trace → a clearer next step and fewer avoidable navigation failures → measurable task completion in a future governed pilot.

The whitepaper states plainly that **no pilot or field outcome exists**.

**Essential vs. supporting features.**

| Essential to the goal | Supporting |
|---|---|
| Situation understanding; retrieval; deterministic eligibility with `unknown`; grounded explanation; required documents and next step; the verified-content workflow (the real bottleneck) | Save/track/timeline; nearby map; voice; notifications; the whole civic-accountability layer; USSD; the hash-chain ledgers |

**Building the app vs. solving the problem.** The code is largely built. Solving the problem needs things the code cannot supply:

1. **An institutional owner** who verifies programme content and rules and keeps them current (Q2/Q4 in [OPEN-QUESTIONS.md](<[Misc]/docs/product/OPEN-QUESTIONS.md>)).
2. **A distribution channel** that reaches people who by definition cannot find things. The UDC/333 partnership is a plausible route but is only an idea.
3. **Evidence** that real citizens identify the right programme and finish more applications.
4. **A remedy path** when the answer is "no" (OPEN-QUESTIONS Q5).

### 2.3 What success would look like (proposed measures; none measured yet)

| Outcome | Measure |
|---|---|
| Right programme found | Share of real citizen narratives where the top 3 contain the programme a trained caseworker would choose (independent, adjudicated labels) |
| Safe certainty | Rate of "eligible" shown when an expert says not eligible (false certainty); rate of `unknown` resolved within N turns |
| Usability for the target user | Task completion and time-to-next-step for low-literacy users; drop-off at fact-confirmation steps; share of turns needing more than 2 confirmations |
| Action | Share of sessions producing a saved plan; applications started and completed (needs institutional data) |
| Content health | Share of programmes `verified`; median age since last verification; time to reflect a circular change |
| Operator value | UDC operator time per enquiry, before and after |
| Remedy | Share of "not eligible" results with a contested outcome and how they were resolved |

---

## 3. Users and Stakeholders

| Stakeholder | Needs | Constraints | Workflow in the product | Expected benefit | Status |
|---|---|---|---|---|---|
| **Citizen in hardship** (seeded personas: Rahima, a widow in Rangpur; Karim, a farmer in Kurigram; Tanvir, a student in Rajshahi) | Know what they may get, why, what documents, where to go | Low literacy, Bangla first, cheap Android, 2G, sunlight, shared devices, may not read SMS | Landing life-event grid → Ask (chat or voice) → confirm facts → see the decision trace → save → action plan → timeline → nearby office | Fewer wasted trips; no "no" because of a question never asked | Verified (code); UX shown in screenshots |
| **Feature-phone citizen** | Check entitlement status, file an issue | No smartphone or data | USSD menu (`*code#`) through a telecom aggregator callback; browser simulator at `/ussd-demo` | Reach without a smartphone | Code present; real aggregator **not contracted** (Documented) |
| **UDC operator / NGO caseworker** | Consistent, cited answers for walk-in citizens | Time pressure, varied training | Named as a deployment mode ("assisted operator interface"); **no operator-specific UI exists**, so they would use the citizen app | Structured fact extraction and traces | **Gap:** Inferred from the route inventory (no operator route) |
| **Union chairman / staff** | Post allocations, enrol beneficiaries, record payments, see issues | Political exposure, low digital capacity | `/budget/new`, `/beneficiaries/*`, `/leader` | Credibility; a record of what was done | Code present (Verified file inventory) |
| **Upazila / Zila officer** | Act on escalated allocations; oversee many unions | Queue load | `/officer` escalation queue; `/leader` roll-up view | A visible queue instead of a suggestion box | Code present |
| **Donor / development partner** | See outcomes only for the programmes they fund | Data-protection limits | `/donor` scoped portal | Transparency without others' data | Code present |
| **Moderator / Administrator** | Curate and **verify** content, moderate, manage users, audit | Separation of duties | `/admin/*`: verify in a separate step (422 if mixed with an edit), read-only rule inspector, AI logs, ledger check | A trust workflow that stops self-certification | Verified (code + README demo) |
| **Content verifier (institutional)** | Assert "I checked this against the circular" | Who holds this role is undecided (OPEN-QUESTIONS Q2) | Admin verify action | Lifts the confidence ceiling (65 → 100) | **Role defined, no person or institution assigned** |
| **Public / journalists / anti-corruption bodies** | See union budgets and ledger integrity without an account | — | `/transparency` (no login) | Accountability | Code present |
| **Telecom aggregator** | Call a USSD gateway | Shared-secret auth | `POST /api/v1/ussd/callback` | — | Code present, unexercised |
| **Programme-owning institutions** (a2i, DSS, DWA, ministries; named in docs) | Correct representation of their rules; demand signals | Licensing of circulars (Q8) | — | Better targeting | No agreement exists (whitepaper §23) |
| **Competition judges** (BCOLBD; possibly the Bangladesh ICT & Innovation Awards, §12) | Clear, checkable claims | Limited time | README, eval commands, demo runbook | — | §12 |

**Observation (Inferred).** The design is centred on the citizen. The stakeholder the problem most depends on, the **institutional content owner**, has a workflow but no actual owner. The intermediary (UDC operator), arguably the most realistic first channel, has no tailored experience.

---

## 4. Product Scope and Capabilities

Status key: **Verified-run** (exercised in this pass) · **Verified-code** (implementation inspected) · **Code present** (files and routes exist; behaviour Documented) · **Simulated** (labelled stand-in) · **Not built**.

### A. Benefits discovery and eligibility (the core)

| Capability | Status | Evidence |
|---|---|---|
| Deterministic rule engine with outcomes `eligible` / `partially_eligible` / `not_eligible` / `unknown`, 13 operators, decisive-only reasons, `ENGINE_VERSION` 2.0.0 | Verified-code + Verified-run | [engine.ts:389-470](src/modules/eligibility/engine.ts#L389-L470); synthetic replay 1,292/1,292; eval 200/200 |
| Missing field → `unknown`; a hard statutory bar → `not_eligible` immediately | Verified-code | `decideOutcome` in [engine.ts:454](src/modules/eligibility/engine.ts#L454) |
| Programme corpus: 42 programmes, 146 rule conditions, 11 categories, 24 organisations, 15 life events, 327 service locations, 5 unions | Verified-run | Seed counts in [src/lib/db/seed/](src/lib/db/seed/) |
| Trust states and confidence ceilings (unverified 65 / pending 75 / outdated 45 / disputed 25 / verified 100) | Verified-code (ceilings), Documented (UI) | [confidence.ts](src/modules/ai/confidence.ts); seed: 37 unverified, 4 pending, 1 disputed, **0 verified** |
| Lexical retrieval: hand-written BM25 (k1 = 1.5, b = 0.75) plus a metadata pre-filter (district, life event, deadline) | Verified-code + Verified-run | [ranking.ts](src/modules/knowledge/ranking.ts), [retrieval.ts](src/modules/knowledge/retrieval.ts); R@3 86.6% on 500 synthetic queries |
| Semantic (embedding) retrieval with Reciprocal Rank Fusion (k = 60) | Code present; **never run** in any reported benchmark | Needs `OPENAI_API_KEY` |
| Ranking 40/15/15/10/10/10; "similar user success" fixed at a neutral 50 | Verified-code | [ranker.ts](src/modules/recommendation/ranker.ts) |
| What-if eligibility check (`POST /eligibility/check`) | Code present | — |

### B. Conversational AI (the "inference model")

| Capability | Status | Evidence |
|---|---|---|
| Pipeline order: redact → understand → evidence policy → ledger → retrieve → engine → plan → render → persist | Verified-code | [conversation.service.ts:411-733](src/modules/ai/conversation.service.ts#L411-L733) |
| Turn understanding by **Jev** (TypeSafe System One, `jev-1.13.0`) answering typed multiple-choice questions about *the writer*; code supplies the numbers and places | Verified-code; live accuracy Documented | [decision/](src/modules/ai/decision/), [candidates.ts](src/modules/ai/candidates.ts) |
| Fallback chain Jev → typed LLM (DeepSeek, same questions) → regex patterns with **every fact held for confirmation** | Verified-run (patterns-only path, no keys) | `demo:jev` run (§15) |
| Evidence policy: accept at p ≥ 0.90, ask to confirm at 0.50–0.90, otherwise not a fact | Verified-code | [policy.ts](src/modules/ai/decision/policy.ts) (all thresholds labelled `PROVISIONAL`; see §8) |
| Evidence ledger per conversation; chat never writes the profile; per-fact Confirm / Not correct | Verified-code | [evidence.ts](src/modules/ai/evidence.ts); `EvidencePanel` |
| Render checks: injection → template; numeric check (money must come from the plan); verifier (Jev, or the typed LLM) for verdict contradiction, misattributed amount, missing caution, unlisted programme, text aimed at a reviewer; **fails closed** | Verified-code | [render.ts](src/modules/ai/render.ts), [grounding.ts](src/modules/ai/grounding.ts), [verifier.ts](src/modules/ai/verifier.ts) |
| Template composer (fixed bilingual templates, no model) | Verified-run | Every no-key turn |
| Personal data redaction before any vendor call; extracted values encrypted in `ai_logs` | Verified-code | [redact.ts](src/modules/ai/redact.ts); `sealed` field in `runTurn` |
| Turn time budget of 32 s with per-stage deadlines | Verified-code | [budget.ts](src/modules/ai/budget.ts) |
| Multi-turn context (follow-ups continue the topic) | Verified-code, **uncommitted**; its test file fails (§8) | Working tree |

### C. Journey management

Save with an 8-status tracker; action plans generated from the programme's own steps; timeline/calendar; notifications (7 types); a 35-field profile with consent-gated health data encrypted with AES-256-GCM; settings (3 themes including sunlight mode, text scaling, Bangla numerals, sessions, data export, account deletion). **Code present / Documented**, consistent with screenshots (`[Misc]/screenshots/04–06`).

### D. Nearby services

A hand-built Mercator map with tiles proxied through the app server, plus real OpenStreetMap/Overpass places, badged separately from the 327 sample locations. **Code present**; screenshot 07; the August deck reports 55 real places near Rangpur.

### E. Identity and access

| Capability | Status |
|---|---|
| Phone + OTP + 4–6-digit PIN; scrypt hashing; JWT access/refresh tokens with rotation and reuse detection; 5-attempt / 10-minute lockout | Verified-code (scrypt); others Documented and cross-checked by the earlier audit |
| OTP check without consuming the code; fix for a refresh race that signed people out | Verified-code, **uncommitted** |
| NID verification | **Simulated** (format check + hash → `simulated_verified`) |
| Residency by GPS point-in-polygon against 5 sample union boundaries, or manual attestation | Code present (sample geometry) |
| Voice OTP | **Not built** (button disabled with a stated reason) |

### F. Voice and reach

Deterministic Bangla/Banglish voice navigation (**Verified-run**, 33/33). Speech-to-text and read-aloud through third-party APIs: Code present, needs keys. SMS adapters (SSL Wireless, BulkSMSBD, Twilio) and a demo outbox: Code present, unexercised. USSD callback and simulator: Code present.

### G–J. Civic-accountability layer ("Shebar Janala phases 0–5")

| Capability | Status |
|---|---|
| Issue reporting (GPS + photo), keyword and optional vision moderation, enforced issue lifecycle, voting | Code present |
| Budget allocations, resident flagging, escalation when ≥ 2 flags **and** ≥ 50% of verified residents | Code present (`budget.service.ts`); tests exist (7) |
| Beneficiary enrolment, entitlements, disbursements; status check by NID hash (shared with USSD) | Code present |
| Two SHA-256 hash chains (financial ledger, audit log) with an offline audit script | **Verified-run** (`ledger:audit`: 8 + 5 rows intact on the local DB copy) |
| Five deterministic anomaly checks; leader, donor and public portals | Code present; screenshots 12–19 |
| Data-retention job, field encryption, Union Parishads Act 2009 self-assessment | Code present / Documented (self-assessment, not legal review) |

### K. Administration

Programme and organisation CRUD; verification in a separate step (anti-self-certification, returns 422 otherwise); versioned rule publishing with a smoke test, and publishing a new rule returns a verified programme to review; moderation queue; AI logs; user, role and civic-role management; 6 background jobs; ledger integrity view. **Code present**; the verify-then-confidence round trip is a README walkthrough (Documented).

### Not built (by design or not yet)

OCR and document capture; voice OTP; live government NID verification; model training or fine-tuning (proposed in the preliminary whitepaper, explicitly *not claimed* in the final one); an appeal or human escalation path for a "not eligible" result; an operator mode.

---

## 5. How the System Works

### 5.1 Architecture

A **modular monolith**: one Next.js 15 (App Router) application.

```
Browser (Bangla/English pages, design-system components) ─┐
Telecom USSD aggregator ──────────────────────────────────┤
                                                          ▼
   Route handlers /api/v1/*  (thin: parse → guard → call one service → response envelope)
                                                          ▼
   Framework-free service modules  src/modules/* (19 domains)
                                                          ▼
   Drizzle ORM  →  libSQL (local SQLite file, or Turso remote)
   External: DeepSeek (generation + typed fallback), Jev (typed understanding + verifier),
             optional OpenAI embeddings, Overpass/OSM, STT/TTS, SMS, vision moderation
```

Auth is enforced twice: by the middleware and again in the `(app)` layout ([layout.tsx](<src/app/[locale]/(app)/layout.tsx>)), so every authenticated page is guarded even where the middleware's list is incomplete (Verified). Civic authority is checked by **title and place together**, never by rank alone (Documented; tested in `tests/civic`).

### 5.2 The principal workflow, traced through the code (`runTurn`)

1. **Redact.** `redactPii(message)` removes phone numbers, ID numbers, email addresses and cued names before any text leaves the server ([conversation.service.ts:425](src/modules/ai/conversation.service.ts#L425)).
2. **Context first.** The previous assistant question is loaded so a bare reply ("45") can be read against it (uncommitted change).
3. **Understand.** `inferCivicFrame` runs Jev, else the typed LLM, else patterns (held). Code extracts numbers, places and clauses ([candidates.ts](src/modules/ai/candidates.ts)); the model only assigns roles (whose age, which income).
4. **Evidence ledger.** `buildLedger` merges the stored profile, earlier turns and this turn. Later statements win; a chat-versus-profile contradiction becomes `unknown` and a question; only `accepted` facts reach the engine.
5. **Retrieve.** BM25 scoped by district and topic, with a fallback to metadata only, plus carry-over of programmes from a follow-up. Optional Jev re-ranking is off by default.
6. **Decide.** `listOpportunities` runs `evaluateEligibility` per candidate and ranks by outcome band first, then the weighted score.
7. **Plan.** At most `MAX_RECOMMENDATIONS` programmes. The system asks one clarifying question *before* recommending when nothing is decided yet or a decisive fact conflicts. Each evaluation is stored with its profile snapshot.
8. **Render.** `renderTurn` runs the model only if a provider is live, then applies the injection → provider → numeric → verifier checks; any failure shows the template.
9. **Persist.** The message and its plan (in the message payload) are stored, and `ai_logs` records engines, versions, the redaction count, a fact summary, encrypted values, render path, verifier verdict and a grounding-failure flag.

**The key invariant** (Verified): the plan (verdicts, reasons, citations, amounts) is fixed before any model writes, and the model's output is only ever text.

### 5.3 Other end-to-end workflows (Documented; code present)

- *Verify a programme:* moderator edits → `pending_review` → administrator verifies in a separate request → ceiling lifts.
- *Budget accountability:* official posts an allocation → ledger entry → residents flag → threshold → escalation to the upazila officer or a visibly unassigned queue → acknowledge or resolve → audit.
- *Entitlement:* enrol by NID hash → disburse (ledger) → status check by web or USSD through the same `buildStatusResult()`.

### 5.4 Data

47 tables ([schema.ts](src/lib/db/schema.ts), Verified count): users, profiles, sessions, OTP challenges, conversations and messages, AI logs, opportunities with versioned rules, document chunks, evaluations (with profile snapshot and engine version), saved items, plans and tasks, timeline, notifications, locations and Overpass cache, unions, issues, allocations, flags, escalations, beneficiaries, entitlements, disbursements, ledger entries, audit log, donor organisations, USSD sessions, SMS outbox and more. Health data is encrypted per field. Retention: conversations 730 days, AI logs 365 days; the ledger and audit log are never deleted (Documented).

### 5.5 Failure handling (Verified in code)

| Failure | Behaviour |
|---|---|
| No AI keys | Pattern understanding (facts held) + template; UI shows "Simulated" |
| Jev failure or timeout | Typed LLM, then patterns; the turn is marked degraded |
| Provider failure | Template, labelled degraded |
| Verifier unavailable | Template (fails closed) |
| Retrieval finds nothing | Model is not called; the plan says so |
| SMS not configured | OTP echoed in dev, or written to the demo outbox; the deployed worker sets `OTP_DEV_ECHO=false` |
| Vision moderation unavailable | Photo flagged for human review |
| OSM/Overpass down | Sample corpus only |

---

## 6. Technical Foundations

| Area | Choice (Verified unless noted) | Why (Documented) |
|---|---|---|
| Language/framework | TypeScript strict (`noUncheckedIndexedAccess`), Next.js 15.5, React 19, next-intl, TanStack Query, Tailwind 3, Zod | — |
| Data | Drizzle + libSQL; one dialect-aware file ([client.ts](src/lib/db/client.ts)) | Zero-install local development; a migration path to the PRD's Postgres |
| Hosting | Cloudflare Workers through OpenNext ([wrangler.jsonc](wrangler.jsonc)); Turso as the durable store; GitHub Actions: typecheck, test, build, deploy on `main` ([cloudflare.yml](.github/workflows/cloudflare.yml)) | Edge cost and latency |
| Password hashing | scrypt, N = 2¹⁵ ([hash.ts](src/lib/security/hash.ts)) | Argon2 needs native code that Workers cannot run |
| Generation model | DeepSeek `deepseek-v4-flash`, thinking disabled (wrangler vars); Anthropic and OpenAI adapters also exist. Raw REST clients, **no vendor SDKs** | — |
| Typed decision model | Jev `jev-1.13.0`, pinned, called at `api.typesafe.ai` with a 2 s timeout and 1 retry | Calibrated probabilities; low latency (p95 about 0.6 s measured) |
| Embeddings | OpenAI `text-embedding-3-small` (optional, never benchmarked) | — |
| Speech | OpenAI-compatible `/audio/transcriptions` (Groq, whisper.cpp, OpenAI); browser fallback | — |
| Datasets | 500-query retrieval benchmark; 200-profile rule contract; 116-case semantic set; 49 verifier pairs; 1,294-case synthetic corpus (uncommitted). **All synthetic, written and labelled by one person** | — |
| Design system | Bhorosha Design System v1.0: 17 sp base, 48–64 dp touch targets, labels always visible, three themes including sunlight, Bangla type rules through `:lang(bn)`, contrast asserted in tests | Low-literacy, outdoor, low-end devices |
| i18n | One `[bn, en]` tuple catalogue; parity checked by the type system ([catalog.ts](src/messages/catalog.ts)) | — |

**Material design decisions** (preserve unless there is a strong reason, §13):

1. The plan is fixed before any model is called.
2. `unknown` is a first-class outcome.
3. Rules are versioned and never edited in place.
4. Verification and editing happen in separate requests.
5. Chat never writes the profile.
6. Thresholds are set per engine and never transferred untested.
7. The hash chain is described as tamper-*evidence* only.
8. Every simulated or degraded state is labelled honestly.

---

## 7. Development History

Reconstructed from the git history of the predecessor repo `Downloads/AccessAI` (59 commits, remote `i-am-mushfiq/AccessAI`), this repo (`i-am-mushfiq/ShebarJanala`, 6 commits), [CHANGELOG.md](CHANGELOG.md), submission documents and deck metadata.

| When | Milestone | Evidence |
|---|---|---|
| Before 2026-07 (date unknown) | **"First Shebar Janala pilot"**: a complaint-centric civic reporting product. Reported as "2 districts, 33 citizens, 102 complaints"; it validated demand but proved costly to run with heavy fieldwork, prompting a pivot | **Documented only** in the preliminary whitepaper `ShebarJanala_whitepaper.pdf` §2.3. **No pilot data, records or artifacts exist** in either repo. The final whitepaper says "no pilot or field outcome has been completed" |
| ≤ 2026-07-28 | **AccessAI PRD v3.0**, "Prepared For: Bangladesh ICT & Innovation Awards 2026"; Part 7 (knowledge pipeline) missing; adversarial PRD review scores it 42/100 | `[Misc]/docs/product/AccessAI.pdf`, `AccessAI-PRD-Review.md` |
| 2026-07-29 | Baseline commit: "AccessAI prototype before voice access" | AccessAI repo `d9822ed` |
| 07-29 → 08-01 | Voice access (deterministic commands, server speech-to-text); real OSM map and places | AccessAI commits |
| 08-19 → 08-20 | **Civic layer, phases 0–5** (tickets SJ-21…SJ-48): identity/residency, issues, budget/escalation, hash-chain ledger, portals, USSD, SMS, encryption, retention | AccessAI commits `9f9dbf8`…`c5e15ce` |
| 2026-08-22 | Pitch deck, **public brand "নাগরিক সাথী / Nagorik Sathi"** ("Engineering project name: AccessAI"), 46 slides; pitches *both halves* (benefits + accountability) as the differentiator | `Nagorik-Sathi-Pitch-Deck.pptx` |
| ~08 (exact date unknown) | **BCOLBD 2026 preliminary-round whitepaper** under the name **Shebar Janala** ("AccessAI is the intelligent service-discovery feature within the Shebar Janala platform"); proposes fine-tuned BanglaBERT/XLM-R extraction, LaBSE embeddings, ASR adaptation | `ShebarJanala_whitepaper.pdf`; audit doc says it "got selected for the final" (Documented) |
| 2026-08-31 | BCOLBD email: final deadline **4 Sep 2026 23:59**; AI weights: whitepaper 30% / deck + poster 30% / pitch 20% / Q&A 20% | Submission-guidelines PDF |
| 2026-09-02 | Exhaustive technical handoff; CI and Cloudflare deploy; docs reorganised | AccessAI `3e069ad`…`002739f` |
| 2026-09-03 | New repo **ShebarJanala**: rebrand, civic-frame inference contract, grounding check, reproducible `npm run eval`, final whitepaper, competition runbook/pitch/Q&A. History later **squashed**: `main` is a single commit `ed06feb`; the CHANGELOG's `468b133` no longer exists | This repo; CHANGELOG |
| 2026-09-03 | Technical documentation v3.1 → v3.5 (docx/pdf); visual whitepaper; live link `shebar-janala.tasknext.workers.dev` | `064e8fd` |
| 2026-09-30 | **Jev semantic evidence layer** (`663a8d5`), then an adversarial audit and fixes for 8 defects (`37cd059`). Key finding: most of the gain comes from the *architecture* (typed questions about the writer), not from Jev specifically | [evaluation/audit/2026-09-30-audit.md](evaluation/audit/2026-09-30-audit.md) |
| 2026-10-04 → now | Rename back to **Nagorik Sathi** (assets committed; code and config uncommitted); auth fixes; multi-turn context; synthetic eligibility corpus; `docs/` moved to the untracked `[Misc]/docs` | Working tree |

**Strategic shifts worth knowing:**

1. **Pitch narrative.** August: "the half nobody else builds" (accountability) is central. September: the pitch notes say mention the civic layer once and focus on constrained civic reasoning ([PITCH-SPINE.md](<[Misc]/docs/competition/PITCH-SPINE.md>)).
2. **AI claims.** The preliminary paper promised trained models; the final paper says "no local model training is claimed". The actual AI is hosted models (DeepSeek, Jev) behind typed contracts.
3. **Pilot claims.** The preliminary paper reports a pilot; the final paper reports none.

**Unresolved:** whether the pilot happened and on what terms; the BCOLBD final result; whether anything was submitted to the ICT & Innovation Awards; which name is final.

---

## 8. Current State of Completion

### 8.1 What works (Verified in this pass)

- `npm run typecheck`: clean.
- `vitest`: **945/949 pass**, 40 files.
- `npm run eval` reproduces the committed numbers exactly: retrieval R@1 68.8%, R@3 86.6%, MRR 0.780; eligibility agreement 100% on 200 profiles; 9/9 safety checks.
- Synthetic corpus: validates (1,294 cases, 42 programmes, 146 conditions, 42 causal pairs); engine replay 1,292/1,292.
- `demo:ai` (Bangla widowhood → fact frame → BM25 → trace; injection attempt has no effect on the outcome), `voice:bangla` 33/33, `ledger:audit` both chains intact. All run with no keys.
- Both live deployments answer HTTP 200 (§8.4).
- No secrets committed in either repo's history (scanned).

### 8.2 Partial or experimental

- The Jev path is real but needs `JEV_API_KEY`. Its accuracy evidence is a 116-case, single-annotator study; no second annotator and no real messages yet ([evaluation/jev/README.md](evaluation/jev/README.md)).
- Semantic retrieval has never been run in a benchmark.
- Voice speech-to-text/read-aloud, SMS, vision moderation and the USSD gateway are code without live credentials.
- Five programme amounts were desk-checked against **news reports** of the FY2026-27 budget and marked `pending_review` or `disputed`. **Nothing is verified** ([VERIFICATION.md](src/lib/db/seed/VERIFICATION.md)).
- **Engine 2.0.0 sign-off is pending**: 1,043 of 67,410 test evaluations (1.55%) moved from `partially_eligible` to `eligible` across four programmes, which is the more harmful direction ([engine-v2-signoff.md](evaluation/audit/engine-v2-signoff.md)).

### 8.3 Defects and discrepancies found (Verified in this pass, with reproduction)

| # | Severity | Finding | Evidence |
|---|---|---|---|
| D1 | **High** (onboarding and demo) | **The documented local quick start is broken.** With a `file:` database, `next dev` returns HTTP 500 on every page that touches the database: `Cannot find module '@libsql/client'` from `webpackEmptyContext`. The runtime-built `createRequire` specifier ([client.ts:49-50](src/lib/db/client.ts#L49-L50)) hides the package from Cloudflare bundling but also from webpack in dev. The maintainer does not see it because their `.env.local` uses a remote libSQL URL | Dev server on port 3107 with a local DB copy → `GET /bn` 500 |
| D2 | **High** (data safety) | **`.env.local` points at a remote libSQL/Turso database** (and holds live DeepSeek and Jev keys), while `data/shebar-janala.db` is 0 bytes. Running `npm run setup`, `db:seed` or `demo:jev` as the README instructs would write to that remote database, which is plausibly the one behind the deployment (Inferred) | Scheme check, values not printed |
| D3 | Medium | **The Jev evaluation does not replay on the working tree.** Uncommitted `questions.ts` bumps the question set to `turn-understanding@2.1.0`, so `eval:jev` offline shows **116 Jev and 116 LLM cache misses** and no Jev results. Thresholds were calibrated on 2.0.0; **2.1.0 is unmeasured** | `eval:jev` run; results restored afterwards |
| D4 | Medium | **4 failing tests**: `tests/ai/conversation-context.test.ts` expects the old context shape; the code now adds `askedField` | `vitest` |
| D5 | Medium | **Off-by-one in money parsing on the fallback path**: "I earn 1200 taka a month" → ৳1,201; "about 5000 taka a month" → 5,001. `parseAmount` reads the article "a" as the number one ([number-words.ts:349](src/lib/format/number-words.ts#L349)). The Jev path's number finder gets 1200 right; the fallback holds the value for confirmation, so the citizen would see ৳1,201 and be asked to confirm it | Isolated probes |
| D6 | Medium | **README claim is out of date.** "With no key… the eligibility decisions… are identical." Since the Jev work, keyless mode holds every extracted fact, so no programme is decided until the citizen taps Confirm. In a 3-turn keyless conversation the assistant asked the same marital-status confirmation **three times, word for word**, and the Widow Allowance ranked 4th behind an education stipend and the freedom-fighter honorarium | `demo:jev` on the local DB copy |
| D7 | Medium (production) | `assertProductionSafety()` and `aiConfigProblems()` are never called at runtime (only `ai:check` uses the latter), and `assertProductionSafety` returns a list rather than throwing | grep |
| D8 | Medium (integrity) | `users/profile` writes `audit_log` directly, bypassing `recordAudit()`, so profile updates fall outside the tamper-evident chain | [route.ts:93](src/app/api/v1/users/profile/route.ts#L93) |
| D9 | Low–Medium | **Two live deployments.** The link in the submitted whitepaper (`shebar-janala.tasknext.workers.dev`) still shows "সেবার জানালা". The working tree renames the worker to `nagorik-sathi` (also live), so deploying from the working tree will **not** update the submitted link | `curl`; `wrangler.jsonc` diff |
| D10 | Low | **The rename is incomplete**: the `demo:ai` banner, `evaluation/results/latest.md`, README, CHANGELOG and docs still say Shebar Janala; the README's `docs/…` links are broken because `docs/` was moved to the untracked `[Misc]/docs` (about 1,600 tracked files show as deleted) | `git status`, demo output |
| D11 | Low (observed in an older artifact) | In the showcased 3 September chat screenshot, the model's Bangla caution says "**যাচাইকৃত** নমুনা" ("**verified** sample"), the opposite of the intended "unverified" warning. This is the kind of error the later verifier's caution check targets, but that check tests for *presence* of a caution, not its correctness (Inferred) | `[Misc]/screenshots/03-chat-bn-response.jpg` |
| D12 | Low | `PlanKind 'answer'` is declared but never produced; several handoff "stale documentation" items persist; [AI-SYSTEM-SPEC.md](<[Misc]/docs/technical/AI-SYSTEM-SPEC.md>) does not mention Jev at all; README counts ("28 endpoints", "31 route files, 51 handlers") disagree with the code (60 route files, 86 handlers) | grep |
| D13 | Process | GitHub `main` is the 3 September snapshot; all Jev and audit work is only on `feat/jev-semantic-evidence` (pushed). A judge cloning the default branch sees pre-Jev code. The CHANGELOG cites a commit that was squashed away | `git ls-remote` |
| D14 | Note | When Jev is not configured, the verifier is the **same** DeepSeek model that wrote the prose, so it checks itself (a documented choice: "rather than no one") | [conversation.service.ts:598](src/modules/ai/conversation.service.ts#L598) |

### 8.4 Not verifiable in this pass

- The production build: `build:verify` failed inside the `next/font` Google loader (a font URL without a recognised extension, under Node v24). This is third-party and environmental; CI uses Node 22. **Inconclusive.**
- Live Jev, DeepSeek and embedding behaviour (keys removed on purpose); SMS, USSD and vision vendors.
- What code each deployed worker runs, and which database it uses.
- The UI walkthrough on current code (blocked by D1); I relied on the 20 screenshots from 3 September and the source.
- Pilot facts; BCOLBD final outcome; submission package contents (videos not found).

---

## 9. Uniqueness and Competitive Position

| Claim | Assessment | Evidence |
|---|---|---|
| "Rules decide, AI explains" | **An established approach applied with unusual rigour.** Rules-as-code and benefit calculators are well known (for example OpenFisca, and benefits calculators such as Turn2us in the UK; Haqdarshak in India does agent-assisted scheme discovery; these comparisons come from general knowledge, not checked here). The novel part is *how strictly* it is enforced: the plan is fixed before the model, numeric and verifier checks fail closed, and the eligibility function has no text input | Verified in code |
| Typed, calibrated evidence contract (questions about the writer, "not stated", code-owned numbers, per-engine thresholds, per-fact confirmation) | **Genuinely distinctive in this setting, and measured.** The audit's ablation shows the *contract* lifts a generic LLM from 75% to 98% precision on the same set; this is model-agnostic and therefore more defensible than any vendor claim | `2026-09-30-audit.md` §1 (single-annotator, synthetic) |
| `unknown` as a first-class outcome, plus "ask the single most useful question" | Good practice, uncommon in chatbots; core to the fairness argument | Verified |
| Bangla-first civic language handling (Bangla/Banglish numbers, district suffixes, clause pinning) | Distinctive locally; **robustness on real dialect and speech is unproven** (thin Banglish data; Jev is weaker on Banglish) | Jev README limitations |
| Built-in honesty (labels, confidence ceilings, demo outboxes) | Distinctive as a product stance; real and consistent across the code | Verified in many places |
| "Cannot hallucinate a benefit, by construction" (Aug deck) | **Overstated.** Programmes and verdicts cannot be invented, but prose can still be wrong where the checks don't look (D11: an inverted caution). Later documents drop the "by construction" wording | — |
| Benefits + local-budget accountability in one platform | **Unusual combination, unproven value**; the team itself demoted it in September. It adds attack surface and stakeholder complexity (§10.3) | Pitch spine |
| "Nothing else on the market does both halves" (Aug deck slide 42) | **Unsupported**; no competitor analysis in the repo beyond generic categories | — |
| "5 unions running today → 4,500" (Aug deck slide 41) | **Misleading if read as deployment**: 5 *seeded sample* unions | Seed (Verified) |
| Hash chain "proves unaltered" | Correctly scoped in the docs as tamper-*evidence* for a single organisation, not a blockchain; fine as long as that framing holds | `LEDGER-INTEGRITY.md` |

**What is defensible:** the curated, verified, versioned knowledge base would be the real moat, but it does not exist yet. The evaluation discipline and safety architecture can be copied, but they are rare and credible. Vendor dependency on Jev, a small typed-model API pinned to `jev-1.13.0`, is a supply risk, partly offset by the measured typed-LLM fallback.

---

## 10. Value and Impact

### 10.1 Intended value

- **Citizens:** a safe first step without knowing programme names; reasons and missing facts made explicit; document checklists; fewer wasted trips; a feature-phone route.
- **Government and programme owners:** a consistent rule representation; replayable decisions (profile snapshot, rule and engine version); a verification workflow with accountability; demand signals; possible support for UDC and 333 staff.
- **Local governance (civic layer):** visible allocations, resident flagging, escalation queues, anomaly detection, a public integrity check.
- **Donors:** scoped outcome visibility.

### 10.2 Feasibility

| Factor | Assessment |
|---|---|
| Technical | High for a pilot. Edge hosting, light dependencies, works without keys |
| Content operations | **The binding constraint.** Verification labour per programme is unmeasured, and rule encoding is error-prone (the engine-v2 sign-off shows how semantics shift) |
| Institutional | No agreements, no owner for verification, licensing of circulars unresolved (Q8) |
| Cost | Every row in the whitepaper's cost table says "not measured". Measured unit costs: Jev about $0.00016 per turn at list price; DeepSeek tokens only |
| Distribution | Unspecified beyond possible UDC, 333 or NGO partnerships |

### 10.3 Risks and possible unintended consequences (Inferred unless cited)

1. **False authority.** Despite badges, a polished answer may be read as an official decision, and a "no" may be felt as the state's refusal with no appeal route (Q5).
2. **Friction-driven exclusion.** The safety design (held facts, per-fact Confirm taps, clarification first) may overwhelm exactly the low-literacy users it targets (D6). Safety and accessibility pull against each other here and need field testing.
3. **Data sovereignty and privacy.** Citizen narratives (redacted by pattern only; names without a cue slip through) go to third-party model APIs, including DeepSeek. Hosting jurisdiction would need review for a government deployment.
4. **Civic-layer misuse.** Small resident groups can trigger escalation (2 flags and 50%), which could be used politically. Complaints tied to verified NID and residency could expose reporters to retaliation. The public page deliberately excludes identities (Documented), but internal access needs governance.
5. **Stale content.** No automated monitoring of circulars; a policy change between reviews means wrong guidance (whitepaper §25).
6. **Vendor and model drift.** Thresholds are tied to a pinned model and question set; D3 shows how easily that link breaks.

---

## 11. Critical Assessment

### Strongest aspects

1. **A coherent, enforced safety architecture.** The single most important property, that no model output can change a verdict, is enforced in the code's structure, tested, and demonstrated offline.
2. **Intellectual honesty and self-audit.** Labels in the UI; "what we do not claim"; an adversarial audit that *revised the team's own thesis* (architecture over model); disclosed contamination, single annotator and overlapping confidence intervals.
3. **Reproducibility.** One-command offline evaluations with response caches and versioned datasets; the main eval reproduced to the decimal in this pass.
4. **Design for the hardest user.** Bangla typography, sunlight theme, 48 dp targets, OTP digits never cleared, voice navigation, USSD.
5. **Engineering quality.** Strict TypeScript, framework-free services, 949 tests including accessibility and contrast contracts, unusually explanatory comments.

### Weakest assumptions

1. Discovery is the main bottleneck (untested; no user research in either paper).
2. Someone will own verification (no owner exists; the product's value depends on it).
3. Low-literacy users will complete a confirmation-heavy flow (untested; D6 suggests friction).
4. Synthetic, author-labelled benchmarks predict real performance (acknowledged; the independent split is empty).

### Major gaps between ambition and evidence

- **Zero verified programmes** after months of work: the trust model has never run end to end with real authority.
- **No field data**, and the earlier pilot claims are unsupported by artifacts and contradicted by the final paper.
- **Scope sprawl.** Roughly half the code base (the civic layer) is outside the current pitch and outside what was validated. It adds maintenance cost, attack surface and stakeholder complexity, and its value is unmeasured.
- **Working-tree drift.** Broken quick start, an unmeasured question set, failing tests, a half-finished rename and two deployments: risky for any judged demo.

### Potential failure modes

- A judge clones `main`, runs the README with a local DB and sees 500 errors (D1, D13).
- A demo runs keyless and loops on confirmation questions (D6).
- Someone runs `npm run setup` against the remote DB (D2).
- An institution asks "who verified this?" and the answer is no one.
- A question-set or model change silently invalidates the thresholds (D3).
- A vendor outage turns every turn into templates (safe, but a weaker experience).

### Trade-offs that are legitimate (not defects)

- SQLite/libSQL instead of Postgres + Redis.
- scrypt instead of Argon2 (a platform constraint).
- A read-only rule editor.
- No bulk actions for citizens.
- Template fallback instead of degraded model output.
- Hash chain instead of a blockchain.
- Holding facts for confirmation (safety-first; needs tuning, not removal).

---

## 12. Evaluation Readiness

### 12.1 Which rubric applies? (three conflicting sources)

| Source | Final-round weighting (AI category) |
|---|---|
| BCOLBD AI Guideline PDF | Technical documentation + code + inference model 40 (completeness 20, code quality and inference model 20); demo video 30; live presentation 30 |
| BCOLBD email of 31 Aug (deadline **4 Sep**) | Whitepaper (≤ 20 pages) 30%; pitch deck + poster 30%; pitch ≤ 10 min 20%; Q&A 20%; prototype mandatory |
| Repo [SUBMISSION-COMPLIANCE.md](<[Misc]/docs/competition/SUBMISSION-COMPLIANCE.md>) (cites the website) | 30% whitepaper / 30% technical docs + code + inference / 20% / 20%; deadline **2 Sep** |

The repo checklist's deadline and weights disagree with the official email. Its owner checklist is unticked, including the mandatory team details (the final whitepaper still says "Pending owner confirmation"; the preliminary whitepaper did name an author). The final result is **Unknown**.

### 12.2 Against the six dimensions in the onboarding brief

These dimensions do not appear in any BCOLBD document. They are consistent with the **Bangladesh ICT & Innovation Awards 2026**, for which PRD v3.0 says it was prepared (Inferred).

| Dimension | Evidence available | Gaps and risks |
|---|---|---|
| **1. Brief description** | Strong. "A bilingual civic intelligence system that turns a citizen's own description of a life situation into relevant public-service options, deterministic eligibility guidance with reasons, required documents and a next step: AI understands language, rules decide eligibility." | The name (three in four months) and scope (benefits only vs. benefits + accountability) must be fixed before submission |
| **2. Uniqueness** | The typed-evidence contract plus a deterministic engine plus fail-closed rendering, with a measured ablation; `unknown`-first fairness; Bangla-first; honesty labelling | Avoid "nothing else does both halves" and "cannot hallucinate by construction". Name real alternatives (myGov, 333, UDCs, rules-as-code tools) and say precisely what differs |
| **3. Value to the public and government** | Clear theory of change; auditability; verification workflow; feature-phone reach; civic transparency | **No field evidence, no partner, no verified content, no cost model.** The value case is argued, not demonstrated. A small, honest UDC usability study would change this dimension most |
| **4. Functionality and features** | A broad, working prototype; offline demos; 945 passing tests; reproducible evals | Fix D1, D4, D6 and D10 before any demo; demo from a committed tag; make sure the submitted link runs the code being described |
| **5. Quality and application of technology** | Strong engineering; justified choices; calibration and ablation discipline; security basics (scrypt, token rotation, encryption, redaction) | The "inference model" is third-party (DeepSeek, Jev), with no owned model, and the preliminary paper promised fine-tuned models. Production-safety checks are not wired in (D7); one audit write sits outside the chain (D8); no penetration test, no monitoring (whitepaper §27) |
| **6. Previous participations and product versions** | Well-evidenced *version* history (§7): AccessAI PRD → prototype → voice → civic phases → Nagorik Sathi deck → BCOLBD preliminary (finalist, Documented) → Shebar Janala final package → Jev evidence layer | The **pilot claims (2 districts / 33 citizens / 102 complaints) have no supporting artifacts** and the final whitepaper contradicts them. Resolve this before repeating them anywhere. The BCOLBD outcome is not recorded. Squashed history removed the cited commit `468b133` |

---

## 13. Key Decisions and Constraints

### Preserve (load-bearing)

1. The plan is fixed before any model call; models produce only text ([render.ts](src/modules/ai/render.ts)).
2. A missing fact gives `unknown`, never `not_eligible`; only a genuinely failed hard condition short-circuits.
3. Rules are versioned; evaluations store the profile snapshot, `ruleVersion` and `engineVersion`; any change in engine semantics needs a new version and a sign-off.
4. Verify and edit in separate requests; a new rule version returns a verified programme to review.
5. Chat never writes the profile; per-fact confirmation; thresholds per engine *and* per question set.
6. Civic authority is checked by title and place together; scope comes from the session, never from the client.
7. Ledger and audit writes go only through `appendLedgerEntry` / `recordAudit`; retention never touches them.
8. The honesty rule: every simulated or degraded state is labelled where it appears.
9. Bhorosha accessibility contracts: labels always visible, no hamburger menu, icon plus word for every status, OTP digits never cleared, 48 dp targets.

### Constraints to respect

- Cloudflare Workers runtime (no native modules, hence scrypt and the `createRequire` workaround).
- Low-end devices and bandwidth.
- Bangla/English parity enforced by types.
- Unverified content must not be presented as authoritative (a deployment gate).
- Third-party model terms and jurisdiction.
- Competition rules (page limits, English, video length).

### Decisions still open

- Product name and pitch scope.
- Who verifies content, and whether verification is per programme or per ministry (Q2).
- Engine v2 sign-off for four programmes.
- An appeal path for "not eligible" (Q5).
- Keep or drop the "similar user success" ranking factor (Q6).
- SMS gateway and BTRC sender ID (Q7).
- Circular redistribution rights (Q8).
- Document capture (Q9).
- Retention periods (Q10).
- District vs. upazila granularity (Q11).
- Whether keyless mode should accept high-precision deterministic facts (D6).
- How to handle the dev-mode database loading (D1).
- Which deployment is canonical (D9).
- Whether to merge to `main` (D13).

---

## 14. Outstanding Questions

1. **Pilot:** did the "first Shebar Janala pilot" (2 districts, 33 citizens, 102 complaints) happen? Where are its records, consent and methods? If it did, it is the project's only field evidence and should be documented; if not, the claim must be withdrawn.
2. **Competition status:** what was submitted to BCOLBD on 4 September, from which commit, and what was the result? Is a Bangladesh ICT & Innovation Awards submission planned, and with which rubric?
3. **Canonical identity:** Nagorik Sathi or Shebar Janala? And is the civic layer part of the product or a separate module?
4. **Deployments:** which code and which database does each worker run? Does the local `.env.local` point at the production database?
5. **Institutional path:** is there any contact with a2i, DSS, DWA, a UDC network or an NGO who could own verification and pilot distribution?
6. **Jev:** is the account active, and what are its terms, cost ceiling and data-handling commitments? Is `jev-1.13.0` guaranteed to stay available?
7. **Real-user evidence:** can 10–20 consented narratives be collected through a UDC for the independent split and a usability check of the confirmation flow?
8. **Question set 2.1.0:** has it been evaluated live? If not, the working tree's understanding behaviour is unmeasured.
9. **Team:** who are the members and roles? The whitepaper fields are still pending, and the live presentation needs a one-minute introduction per member.
10. **Data jurisdiction:** is sending redacted citizen text to DeepSeek acceptable for the intended institutional partners?

---

## 15. Onboarding Coverage and Evidence

### Inspected

| Area | Depth |
|---|---|
| README, CHANGELOG, package/config files (`package.json`, `wrangler.jsonc`, CI workflow, `.env.example`, `.env.local` key *names* and DB scheme only) | Full |
| Product docs: PRODUCT-HANDOFF (sections 1–7, 18–22), OPEN-QUESTIONS (full), PRD v3.0 (opening and structure), PRD review (verdict and findings list) | Full / partial as noted |
| Competition: pitch spine, Q&A playbook, demo runbook, submission compliance; BCOLBD AI guideline PDF and final-round email PDF (full); final whitepaper (sections 01–03, 22–31 + outline); preliminary whitepaper `ShebarJanala_whitepaper.pdf` (opening, pilot section, AI strategy); WHITEPAPER-CODEBASE-AUDIT (full); Aug 2026 pitch deck (all 46 slides, text) | As noted |
| Technical docs: headings of DEVIATIONS, EXTERNAL, KNOWLEDGE-PIPELINE, TESTING, COMPLIANCE, LEDGER-INTEGRITY; AI-SYSTEM-SPEC (opening, checked for Jev) | Outline level |
| Jev: `decision/ARCHITECTURE.md`, `evaluation/jev/README.md`, the 2026-09-30 audit, engine-v2 sign-off, `VERIFICATION.md`, `policy.ts`, `jev.ts` header | Full |
| Source read: `engine.ts` (types, evaluate, outcome), `conversation.service.ts` (`runTurn` in full), `render.ts` (full), `nlu.ts` income extraction, `number-words.ts` `parseAmount`, `client.ts` loader, `env.ts` safety functions, middleware, `(app)` layout, profile route audit write, `ranking.ts`, `ranker.ts`, `hash.ts`, `candidates.ts` | Targeted |
| Source surveyed: full file and line inventory of `src/` (about 48k lines), module sizes, route and page counts, schema table count, test inventory per area | Inventory |
| Git: both repos' full logs and branches, `ls-remote`, uncommitted diffs (rename, auth, questions, conversation context) | Full |
| Screenshots: 3 of 20 viewed (landing, chat, eligibility trace); the rest known by filename and deck descriptions | Partial |
| Sibling `Downloads/JEV` folder: identified as unrelated fintech research; not read | Skipped |

### Executed (all local; DB = a scratchpad copy of `data/jev-smoke.db`; all API keys removed; tracked eval outputs backed up and restored byte-for-byte)

| Command | Result |
|---|---|
| `npm run typecheck` | Pass |
| `vitest run` | 945/949 pass; 4 failures in `conversation-context.test.ts` |
| `evaluation/run.ts` (`npm run eval`) | Reproduced committed numbers exactly |
| `evaluation/jev/run.ts` (offline) | Non-reproducing on the working tree: 116/116 cache misses (D3) |
| Synthetic validate / engine / NLU stages | Valid; 1,292/1,292; NLU F1 0.587, 429/1,292 status matches, 9 false "eligible" if pattern facts were accepted |
| `demo:ai`, `demo:jev`, `voice:bangla`, `ledger:audit` | Run; findings in D5, D6, D10 |
| `next dev` on a local DB | HTTP 500 (D1) |
| `build:verify` (dummy DB URL, as in CI) | Failed in the `next/font` loader: inconclusive |
| `curl` both deployed workers | HTTP 200; brands differ (D9) |
| Secret scan of both repos' histories and the eval cache | Nothing found |
| Probes for `parseAmount` / `understand` / `findNumberCandidates` | D5 isolated to the fallback path |

### Could not check

- Live model behaviour (deliberately no paid calls).
- Vendor integrations.
- Current UI walkthrough (D1).
- Deployed code and database identity.
- Pilot records; BCOLBD outcome; submission videos.
- Full text of DEVIATIONS/EXTERNAL/TESTING/KNOWLEDGE-PIPELINE, the docx technical documentation v3.1–3.5, and the visual whitepaper PDFs (only the live link was extracted).
- Accessibility behaviour beyond the existing automated contracts.

*No source code was modified during onboarding. Temporary probe scripts were created and deleted; this report is the only new file.*
