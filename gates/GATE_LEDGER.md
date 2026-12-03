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
| G4 | FULL_EXPERIMENT (incl. cost approval) | **PASS** | 2026-12-02T14:35Z | 2026-12-03T12:50Z | Kilo (user-approved $40 ceiling, spend limit $0) | G3 PASS (✓); verdict rules pre-registered (✓ 2026-12-02); budget raised to $40 by user (E-029); slice-corruption recovery (E-039) | **all six arm/seed runs COMPLETE, 1,000/1,000 rows each, all evaluated by the authors' scorer**; stats: mean gain **+2.1491 pp ± 0.3489 (SD_run)**, gains +1.81/+2.13/+2.51; rule: mean > 0 AND > 2×SD → **not falsified**; per-seed bootstrap CIs exclude 0; Wilcoxon p ≤ 0.0172; HF `reports/g4_report.md` + `g4_statistics.json`; actual spend **$31.74 of $40, $0 out-of-pocket** | model `81a287ca…`, dataset `5de159f0…`, author code `2429c8a1…` | scientific claim SUPPORTED for Qwen3.5-27B (not falsified, positive gain in all seeds, v2 agreement within 0.34 pp); healthcare study negative in all seeds (recorded as a per-study observation); single-model scope | G5 gates: independent validation (Lor/ML Intern) before publication |
| G5 | FULL_EXPERIMENT | **PASS** (executed within the user-approved G4 gate — see G4 row) | 2026-12-02T14:35Z | 2026-12-03T12:50Z | Kilo | G4 approval covered the six primary runs + final evaluation | the six runs and statistics listed in the G4 row; no extra seeds or ablations | same pins | single-model scope; no publication claims | G6 independent validation |
| G6 | INDEPENDENT_VALIDATION (user task G5) | **WARNING** (data uploaded + ML Intern access verified; Lor access pending ONE user action: fine-grained read token setup) | 2026-12-03T15:02Z | — | Lor / ML Intern | G4 PASS (verified); privacy gate passed (0 original-UUID leaks); user-approved upload (E-043) | private repo saaga/privacysim-g5-validation @ upload commit d46594dd (private=True verified; export sha256 2709fc23... matches local; 56,400 rows); validation/ docs + handoffs @ 14fb1f2; Trackio 8 runs verified | export built from the six final outputs (bbc683f lineage) | Lor token: /api/tokens 401 (no programmatic creation) - user creates a fine-grained read-only token scoped to the repo and connects it in Lor's credential mechanism; ML Intern access VERIFIED via the existing session | user sets up Lor's token -> access test -> reviewers start |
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
