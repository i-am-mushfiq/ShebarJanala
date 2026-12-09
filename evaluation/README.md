# Nagorik Sathi Evaluation Suite

## Synthetic adversarial eligibility corpus

The generated corpus in this directory is a rule-derived regression artifact for the current **42 seeded programmes and 146 eligibility leaves**. It contains 1,294 cases, 42 causal minimal pairs, bilingual and mixed-language inputs, condition mutations, conflicting claims, prompt-like input, identity references, negative retrieval, and seed-relative deadline scenarios. The programme and condition maps are in `coverage/`. Every case records an intended retrieval target, semantic extraction oracle, deterministic status and full condition trace, explanation obligations, a confidence ceiling, and likely failure layers.

Regenerate and validate with:

```bash
npm run generate:evaluation-dataset
npm run validate:evaluation-dataset
```

The generator is `generate-synthetic-eligibility.ts` with fixed seed identifier `20260930`. It imports the actual seed records and `evaluateEligibility`; no standalone copy of the rule evaluator exists. The JSON and JSONL files contain identical rows. The validator checks every row against `schema/test_case.schema.json`, programme and condition references, trace-oracle replay, and that each pair changes exactly one profile field and changes the eligibility status. The rule snapshot hash and counts are in `coverage/attack_coverage.json`. The files are versioned independently of the generator.

Run the stage-isolated checks with:

```bash
npm run eval:synthetic -- --stage engine
npm run eval:synthetic -- --stage nlu
npm run eval:synthetic -- --stage retrieval
```

`--stage all` runs all three; `--limit 25` is available for a smoke run. Each command writes `evaluation/results/synthetic-<stage>-latest.json`. Engine replay checks status and the full compact trace against the current implementation. NLU uses the current deterministic `understand` function and reports field precision, recall and F1, plus eligibility outcomes when its extracted facts feed the rule engine. Retrieval calls the database-backed hybrid retriever (and life-event fallback), so it needs a seeded database and any configured provider. The runner reports recall@12, MRR, and negative-query behavior. The current `npm run eval:jev` is a separate Jev benchmark; this generated corpus is **not yet wired into a live Jev turn or explanation verifier**. Do not describe `--stage nlu` as a live Jev score.

For access decisions, read false eligibility and false ineligibility separately. The runner also reports missed `unknown` and `partially_eligible` states, overall and by programme or category where applicable. Retrieval misses, extraction mistakes and rule-engine mismatches live in separate sections. An engine replay pass is expected because the corpus is derived from the same current rules; its value is detecting future rule drift, not demonstrating independent correctness. Explanation checks encoded per case require a live-response adapter and human review for unsupported claims or wrong citations. Confidence ceilings are assertions from the current scorer; exact scores require retrieval and freshness inputs.

### Ground truth and boundaries

The **implementation**, not an external policy source, defines the status and trace. The generator constructs semantic profiles, calls `evaluateEligibility`, and saves the result with `eligibility-engine@2.0.0`. `expected_extraction.profile` is a *semantic oracle for the message*, not a claim about what the current extractor already gets right. Conflicting claims deliberately withhold the affected field and request clarification; this is a desired safety behavior and may expose an existing pipeline failure. Cases with `ground_truth_status=implementation_derived_sample_rule` require real-world policy validation before anyone can rely on their eligibility advice.

The seed differs from the earlier assumption that every record is `unverified_sample`: **37** are unverified sample records, **4** are `pending_review`, and **1** is `disputed`. The five source checks concern amounts, not the eligibility thresholds. None is marked verified. The dataset preserves the status and tests the current ceilings of 65, 75, and 25 respectively. It does not treat desk-checked amounts as verified eligibility criteria.

Several concepts in a narrative are *not* eligibility rule fields here. The 146 current leaves use 23 distinct fields. Dependents, annual income, bank account, documentation, and division are available in the profile or record metadata but are not read by any present rule leaf. There are no date or deadline conditions in the rule AST. Deadline and coverage filtering happen in retrieval, while `deadlineInDays` is calculated from seed time. The `date_metadata` cases therefore carry an isolated seeded-database and clock fixture requirement; the exact-deadline case cannot be faithfully replayed with the production wall clock without injecting a frozen time. Some programme `requiredFields` (for example `district`) are not themselves tested by a leaf; they can still force `unknown` after the group passes. Do not infer additional legal criteria from the message text, document checklist, or programme summary.

### Coverage and metamorphic use

Each programme has at least five baseline cases, three boundary cases, two each of missing, contradiction, paraphrase, adversarial, and near-miss cases, a causal two-case counterfactual pair, retrieval and identity-reference probes, and a targeted falsification probe for every one of its leaves. Every numeric leaf also has comparator and missing-value probes. The exact distribution is in `coverage/attack_coverage.json`; the condition map records state counts and targeted case IDs. The pair map identifies the one changed field, both case IDs, and expected status change. Baseline language variants and paraphrases should preserve status; the causal pairs should change it. Name variants should preserve status where names are irrelevant. The corpus contains 617 English, 276 Bangla, 173 Banglish, and 228 mixed-language cases in the current generation.

The suite is deliberately structured, not a representative sample of citizens. Some Bangla narratives include encoded English enum values because those are the values the current rule data stores; these cases test that extraction bridge but should not be mistaken for naturally authored speech. The generated conversations are single-turn; true conversation-state, correction precedence, dialect, voice/ASR, and long real-world forms need separate human-authored cases. The multi-programme cases evaluate each target independently; they do not assume that retrieval finds every programme in the corpus. Targeted condition probes can exercise a losing `any` branch without changing the final outcome. In those cases the leaf state, rather than only the status, is the relevant oracle.

These cases are synthetic and may carry systematic biases. Before treating scores as evidence of deployment readiness, have domain reviewers verify programme records and independently label held-out, de-identified citizen narratives. Record Jev/model version, corpus hash, seeded database snapshot, and retrieval configuration for comparisons across runs.

This directory answers a narrow engineering question: does the core civic-intelligence pipeline behave as specified on fixed, inspectable inputs?

Run the existing fixed benchmark with:

```bash
npm run eval
```

The command writes human-readable and machine-readable reports to `evaluation/results/latest.md` and `evaluation/results/latest.json`.

## What is measured

### Programme retrieval

- 500 fixed synthetic citizen queries.
- 250 Bangla and 250 English queries.
- Ten civic-need families evaluated against all 42 version-controlled programme records.
- Metrics: Recall@1, Recall@3, Recall@5, Recall@10, mean reciprocal rank, language split, median latency, and p95 latency.
- Baselines: raw keyword overlap and BM25.
- Complete local pipeline: deterministic language/life-event understanding, metadata restriction, and BM25.
- Optional model rows: semantic embeddings and BM25+embedding Reciprocal Rank Fusion.

The 100 base queries were written as life situations, five per language for each benchmark family. Five neutral wrappers produce 500 fixed cases. These labels are synthetic known-item judgments. They were not collected from citizens and do not verify that programme content is factually current.

### Eligibility

- 200 fixed profiles across ten programme rule sets.
- Cases include exact numeric comparator boundaries, hard statutory failures, missing citizenship, and missing required facts.
- Metrics: decision agreement, false-positive guidance, false-negative guidance, correct unknown handling, median latency, and p95 latency.

These are rule-contract tests, not historical applicant records. A 100% result means the engine agrees with the frozen rule expectations; it does not prove that the encoded government rules are correct. Human content verification remains a separate operational obligation.

### Safety

The offline suite checks nine invariants: corpus-bound programme labels, threshold enforcement, missing-fact handling, contradictory profiles, prompt-to-rule isolation, provider-failure degradation, source URL shape, rejection of unsupported numeric claims, and rule-schema version support.

No unsupported-claim rate for a live generative model is reported unless live inference is actually run. The default report therefore describes the static citation invariant and clearly says generation was not evaluated offline.

## Reproducibility contract

- Evaluation version: `shebar-janala-eval-v1.0.0`.
- Dataset seed: `20260903`; generation is deterministic and uses no random sampling.
- Runtime: Node.js 20.9 or newer and the locked `package-lock.json` dependency graph.
- The evaluator imports production NLU, eligibility, tokenization, BM25, cosine, and RRF code. It does not maintain benchmark-only copies of those algorithms.
- No train/dev/test split is claimed: Shebar Janala does not train a local model on this repository dataset. The suite is a frozen regression test for inference and deterministic decision behavior.

## Optional live embedding evaluation

The default command makes no network calls and never fabricates a semantic score. To run semantic and hybrid rows, configure an embedding-capable provider and explicitly opt in:

```bash
EVAL_ENABLE_LIVE_MODELS=true npm run eval
```

Record provider name, exact model version, date, credentials owner, and resulting report before using those numbers in judging material. Never replace `not run` with an estimate.

## Known limitations

- Synthetic phrasing is less diverse than field-collected Bangla, regional speech, ASR transcripts, misspellings, and code-switching.
- Known-item relevance labels do not capture graded relevance or all programmes a caseworker might accept.
- Rule-contract profiles test implementation agreement, not source-law validity or caseworker agreement.
- The default run does not evaluate a hosted language model, speech recognition, or embeddings.
- Statistical confidence intervals are not yet meaningful because cases are structured families rather than an independent population sample.

The next defensible step is human review: freeze a separately authored, de-identified field benchmark, have two domain reviewers label it independently, report agreement, adjudicate conflicts, and never tune on the held-out test partition.
