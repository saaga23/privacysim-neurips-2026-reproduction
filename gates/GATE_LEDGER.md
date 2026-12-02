# GATE_LEDGER.md — authoritative gate ledger

Canonical location: this GitHub repository. The Hugging Face copy
(`gates/GATE_LEDGER.md` on `saaga/privacysim-repro`) is a **mirror**; its origin
commit is recorded in the mirrored file. Statuses: PASS, FAIL, BLOCKED, NOT RUN,
UNVERIFIED, WARNING. A gate is PASS only with evidence from actual execution or
verification. Experiment P0 blockers are tracked separately from pre-audit
corrections (P1).

| Gate ID | Gate | Status | Start (UTC) | Completion (UTC) | Owner | Prerequisites | Evidence | Source revision | Outstanding issues | Next action |
|---------|------|--------|-------------|------------------|-------|---------------|----------|-----------------|--------------------|-------------|
| G0 | RESEARCH | **PASS** | 2026-11-30T21:52Z | 2026-11-30T22:18Z | Kilo | Paper + claim in official list | Claim list row 413 of 1,046 (`Neurips-2026-MLIntern-Repro/papers`); GitHub `docs/claim-list-check.md`; pins in `metadata/source_manifest.json` | arXiv v2; author commit `2429c8a1…`; dataset `5de159f0…` | Author-side anomalies A7–A11 (recorded, not ours to fix) | — (done) |
| G1 | PROTOCOL_REVIEW | **PASS** | ≤2026-12-01T20:51Z (Lor-side start not recorded) | 2026-12-01T20:54Z | Lor (review) / Kilo (integration) | G0 | `reviews/LOR_PROTOCOL_REVIEW.md` on HF @ `b641c69` (sha256 `b8e72744…4118`, byte-identical to original); links in GitHub README/PROTOCOL pointer; ledger updated | review reviewed our code @ `f57a8b2` and artifacts @ `d082d53` | 5 × P0 open; pre-audit corrections required (§9 items 1–4) | Apply §9 items 1–4, then G2 |
| G2 | MANIFEST_AUDIT | **PASS** | 2026-12-01T22:07Z | 2026-12-01T22:16Z | Kilo (user-approved corrections) | §9 items 1–4 applied (D-1, D-2, D-4, D-5, R-2, R-3; D-3 pre-declared as D-013) | HF `outputs/manifest/E-022-manifest-audit/manifest_audit.json` + `manifest_audit.md` — **27/27 checks, 0 findings**; mappable ground truth 9,400/9,400; uuid5 1,000/1,000; prompts byte-equal to the authors' builder; two-arm join exact | author code `2429c8a1…`; dataset `5de159f0…` (pinned); data hashes in the audit JSON | none from the audit itself; pre-smoke corrections (§9 items 5–11) still open | G3 prerequisites |
| G3 | SMOKE_TEST | **PASS** | 2026-12-02T12:49Z | 2026-12-02T13:17Z | Kilo (user-approved $5 ceiling, spend limit $0, budget $5 user-set) | G2 PASS (✓); all pre-smoke corrections verified (E-023, 39/39); financial safeguards active (D-017: budget $5 + spend limit $0, user-set); prep verified (E-026) | HF `smoke-tests/run-20261202-smk42/` (aggregates + summary; Trackio run `bf442491540143ceab610ad2f3700f2e` persisted and verified); **200/200 finish_reason=stop, 0 truncation, 0 empty; scorer plumbing 200/200, model_missing 0, model_unmapped 0; NO accuracy computed (R-6)**; actual spend $1.534 of $5 (billing report) | model `81a287ca…`, dataset `5de159f0…`, harness `011f5fa…`, author code `2429c8a1…` | pipeline operational; scientific claim NOT tested (smoke ≠ result); G4 ceilings to be re-approved from measured numbers | G4 COST_APPROVAL |
| G4 | COST_APPROVAL | **BLOCKED** | — | — | Kilo + user | G3 PASS (✓ 2026-12-02); cost projection from MEASURED smoke numbers: ≈ $22–27 for 3 seeded runs (1.5× margin ≈ $33–40); separate user approval required | measured: 737.5 tok/s decode, 3,240 mean completion tokens, 228.6 s engine load; projection in HF `smoke-tests/run-20261202-smk42/smoke_summary.md` | measured run `run-20261202-smk42` | none | user decision on G4 budget |
| G5 | FULL_EXPERIMENT | **BLOCKED** | — | — | Kilo | G4 PASS; P0-1…P0-5 resolved (✓ implementation verified in G3); verdict rules pre-registered **before** results (✓ 2026-12-02) | none — no full run ever started | — | single-model scope; k ≥ 3 seeds orchestrated | after G4 |
| G6 | INDEPENDENT_VALIDATION | **NOT RUN** | — | — | Lor / ML Intern | G5 PASS | — | — | — | after G5 |
| G7 | PUBLICATION | **NOT RUN** | — | — | Kilo | G6 PASS; scientific + security review; Space + submission artifacts | — | — | upstream license review open (G-3) | after G6 |

## P0 blockers (experiment-blocking; separate from pre-audit corrections)

| ID | Blocker | Status | Owner | Evidence |
|----|---------|--------|-------|----------|
| P0-1 | Thinking disabled + 1,024-token cap (≠ Table 3 configuration) | **RESOLVED 2026-12-02** (config restored; verified live in the smoke: thinking on, 32,768 tokens, 0 truncation) | Kilo | review §8/§9 item 5 (`M-1`); E-023/E-027 |
| P0-2 | Fixed "~3 pp" falsification band; overlapping verdict rules | **RESOLVED 2026-12-02** (pre-registered rules in `docs/methodology.md` + PROTOCOL.md, before any run) | Kilo | review §8/§9 item 9 (`S-1`) |
| P0-3 | v1/v2 target unresolved — both values pre-registered (v1 34.53→36.41; v2 34.54→37.03), decision rule pending | **RESOLVED 2026-12-02** (both references pre-registered; the official criterion is judged on v1, numerical agreement on v2) | Kilo | review §8 (`S-2`); HF `metadata/claim.json` |
| P0-4 | No repeated runs planned (k ≥ 3 seeds required) | **RESOLVED 2026-12-02** (orchestration implemented; seed 42 exercised live in the smoke; seeds 43/44 ready for G4) | Kilo | review §8 (`S-6` + §7); E-023/E-027 |
| P0-5 | Modal `full()` outputs written to ephemeral storage; paid run lost | **RESOLVED 2026-12-02** (volume-backed outputs verified live: outputs.csv + author probe on `/logs/runs/<run_id>/`, committed per batch) | Kilo | review §8 (`R-1`); E-023/E-027 |

## Pre-audit corrections (P1; gate G2 prerequisites)

D-1, D-2, D-4, D-5 (dataset/audit), R-2, R-3 (script plumbing) — status **OPEN**, tracked as the "pre-audit corrections" phase in PROJECT_STATE.md.

## Notes

- 2026-11-30: workspace bootstrapped; HF Jobs verified in the user namespace (job `6b0df1d154072e8b71739b1f`); org-namespace jobs blocked (403, `job.write`) — documented fallback to user namespace.
- 2026-12-01: GitHub workspace created; HF dataset reorganised; Lor review integrated; Trackio `PrivacySIM-Reproduction` registered (failed attempts preserved in EXECUTION_LOG E-014…E-016); Modal storage/secrets/spending inspected; connectivity verified across all five services.
- No experiment, inference call, GPU workload or accuracy number exists anywhere in this project.
