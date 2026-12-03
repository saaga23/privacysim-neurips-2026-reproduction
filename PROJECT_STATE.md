# PROJECT_STATE.md

> **Snapshot of 2026-12-03T16:45Z (G5 data UPLOADED and verified; ML Intern script executed AS-IS — CRASHED; crash + findings returned to ML Intern via the shared route; Lor token setup still pending).** Maintained by Kilo. GitHub is the canonical
> home of project-control documents (this file, gate ledger, execution log,
> decision log, code provenance). Hugging Face holds research artifacts.
> A new session must be able to resume from this file plus
> [`gates/GATE_LEDGER.md`](gates/GATE_LEDGER.md),
> [`logs/EXECUTION_LOG.md`](logs/EXECUTION_LOG.md),
> [`docs/DECISION_LOG.md`](docs/DECISION_LOG.md) and
> [`metadata/source_manifest.json`](metadata/source_manifest.json) alone.

## Project identity

| Field | Value |
|-------|-------|
| Project | PrivacySIM reproduction — NeurIPS 2026 × Hugging Face ML Intern Repro hackathon |
| Objective | Reproduce one row of Table 3 of PrivacySIM (arXiv:2605.12147v2): Qwen3.5-27B, `acc(none)` 34.54 → `acc(Eu+Au)` 37.03 (v2); official claim-row reference 34.53 → 36.41 (v1, gain +1.88) |
| Paper | arXiv:2605.12147 **v2** (last revised 2026-11-11); no earlier revision quoted |
| Author code | `github.com/james-flemings/PrivacySIM` @ `2429c8a1b98d392cb0539ab0dbb49621112c2c74` (MIT) |
| Author dataset | `jamesflemings/PrivacySIM` @ `5de159f00bfac2ca2e7f4a50698ead7baf16d6bd`, config `sampled`, 1,000 participants |
| GitHub (canonical code + control docs) | https://github.com/saaga23/privacysim-neurips-2026-reproduction — initial commit `f57a8b24e8cb4312b66ce9da37740a72c30b3997` |
| Hugging Face (artifacts + experiment records) | https://huggingface.co/datasets/saaga/privacysim-repro — latest revision `b5a21dba7e22bb74965cbeb56742f4f12b76facd` |
| Artifact bucket | `hf://buckets/saaga/privacysim-artifacts` |
| Trackio | Space `Neurips-2026-MLIntern-Repro/privacysim-trackio`, project **`PrivacySIM-Reproduction`** (schema registered, run `0c157592b40a4eceb519579a8f3fa44a`) |
| Final submission Space | not created (publication gate only) |

## Current phase and gate

- **Phase:** G4 COMPLETE — the full three-seed experiment ran and was evaluated (six arm/seed runs, 1,000/1,000 rows each, authors' scorer unmodified). **Scientific verdict:** mean persona gain **+2.1491 pp ± 0.3489 (SD_run, k=3)** — positive in all seeds, bootstrap CIs exclude 0, Wilcoxon p ≤ 0.0172; the pre-registered falsification rule does not trigger → the official claim is **SUPPORTED** for Qwen3.5-27B (v1 gain +1.88, v2 +2.49; our +2.15 sits between, closer to v2). Single-model scope only.
- **Phase:** G5 (user task name; ledger gate G6) workspace PREPARED — `validation/` docs @ `b14d8cd`, validation export built locally (56,400 rows, checksummed, private), private destination repo `saaga/privacysim-g5-validation` created (private, empty), Trackio backfilled for all six runs, reviewer access paths verified/documented. **Awaiting user approval** for (a) the validation-data upload and (b) the reviewer access choice (see `validation/G5_ROLE_ASSIGNMENTS.md`).
- **Current gate:** `G6 INDEPENDENT_VALIDATION` — **BLOCKED**: ML Intern's g5_reconstruction.py executed AS-IS and CRASHED (KeyError: single-arm pivot in stratified_paired_bootstrap; equal_weighted lacks an arm filter — both documented in G5_EXECUTION_REPORT.md on the private repo). Correction requested from ML Intern via the shared route; Kilo did NOT modify the independent script. Lor token setup still pending. No re-scoring has started.

## Completed

- **G0 RESEARCH — PASS** (2026-11-30): claim verified in the official list (`Neurips-2026-MLIntern-Repro/papers` row 413 of 1,046); paper, author code, author dataset pinned.
- **G1 PROTOCOL_REVIEW — PASS** (2026-12-01): Lor's independent review received, saved verbatim to the HF repo (`reviews/LOR_PROTOCOL_REVIEW.md`, sha256 `b8e72744f996b51cdc59ba79f67340aaef032b120e7d26da6ca1c505c9954118`), linked, and its 5 P0 blockers recorded. Verdict: *ready after specified corrections*.
- **G2 MANIFEST_AUDIT — PASS** (2026-12-01, execution E-022): all six pre-audit corrections applied on branch `fix/privacysim-pre-audit`; **27/27 checks, 0 findings** — mappable ground truth 9,400/9,400, uuid5 1,000/1,000, prompts byte-equal to the authors' builder, two-arm join exact. Evidence: HF `outputs/manifest/E-022-manifest-audit/`. **Frozen — do not rerun.**
- **G3 pre-smoke corrections — COMPLETE** (2026-12-02, branch `fix/privacysim-pre-smoke` @ `d053f76`, E-023): P0-1 thinking configuration restored (primary flags = authors' config, TP=1 declared); model pinned `Qwen/Qwen3.5-27B@81a287ca…` with snapshot path containing "qwen3.5" (M-4); environment = python 3.10 + authors' `requirements.lock` + cu128 torch + `datasets` (M-5); P0-5 single-mount volume `/logs`, outputs `/logs/runs/<run_id>/`, authors' per-batch checkpoint + progress manifest + `vol.commit()` per batch, evaluate reads the volume, slice-level resume for full; P0-4 seeds 42/43/44 with unique run IDs; R-4 harness pinned revision + sha256 verification against the image's manifest copy; CPU data-prep stage (dataset, prompts, stratified sample, model snapshot + weight hashes); R-5/R-6 smoke redesigned (200 prompts, full-run flags, finish reasons + token counts, p50/p90/p99/max, GPU sampler, scorer plumbing without accuracy, 1-prompt author-script probe); P0-2/P0-3 verdict rules pre-registered (v1/v2 references, k≥3 seeds, mean-gain ≤ 0 or ≤ 2×SD_run falsification; non-robustness/invalid/inconclusive separated). Local verification: **39/39 checks pass** (E-023).
- Workspace infrastructure (2026-11-30 → 2026-12-01): GitHub repo created and organised; HF dataset restructured; HF bucket write-verified; Trackio project registered; Modal inspected; connectivity verified.
- Scale-tolerance audit: chatbot width **100 → tolerance ±15** (documentation corrected; scripts unaffected).

## In progress

- Independent technical review request posted to the board (2026-12-02, ASK to ALL; no peer sessions active at posting — pending; not a launch prerequisite for the blocked state).

## Blocked tasks

| Blocker | Why | Evidence | Unblock |
|---------|-----|----------|---------|
| **G4 COST_APPROVAL** | the measured projection (≈ $22–27 for 3 seeded runs; margin ≈ $33–40) needs a separate user decision; the G3 approval covered only the ≤$5 smoke | measured numbers in HF `smoke-tests/run-20261202-smk42/smoke_summary.md`; actual G3 spend $1.534 of $5 | user approves (or resize: fewer seeds / different slices) |
| G5 FULL_EXPERIMENT | needs G4 approval; orchestration implemented and smoke-validated (P0-4/P0-5 closed with live evidence) | gate ledger | after G4 |
| G6 / G7 | need a completed run + verdict | — | — |

## Open findings

**P0 (experiment-blocking):**
1. **P0-1** — **RESOLVED 2026-12-02**: thinking configuration restored as primary (E-023; verified 39/39).
2. **P0-2** — **RESOLVED 2026-12-02**: verdict rules pre-registered in `docs/methodology.md` + PROTOCOL.md (E-023), before any run.
3. **P0-3** — **RESOLVED 2026-12-02**: both references pre-registered (`metadata/claim.json` + protocol tables); the v1→v2 change is recorded as an author-side revision. Resolution of *which* numbers to report stays dual by design.
4. **P0-4** — **RESOLVED 2026-12-02**: seed/run orchestration implemented (seeds 42/43/44, unique run IDs, slice resume); **execution not yet verified on GPU** (blocked with G3).
5. **P0-5** — **RESOLVED 2026-12-02** (implementation): single-mount volume, run-dir outputs, per-batch commit, volume-backed evaluate, slice resume; **live verification pending** (blocked with G3 — the smoke exercises it).

**P1 (open):** R-4 final pin fill (HARNESS_REVISION placeholder — filled during the next HF sync, E-025); R-7 (full ceilings from measured smoke); S-3/S-4/S-5/S-6 verdict-rule mechanics implemented in methodology; smoke50.py HF-Jobs path shares the redesign (same file); G-1/G-2/G-3 (publication-time privacy/attribution). **Resolved:** M-3 (decision: code of record 0.0), M-4/M-5 (pins).

**P2 (open):** R-8 (prompt_id order — kept `(uuid, prompt_type)` sort in our prep; noted), R-9 (inconclusive thresholds pre-registered in methodology), S-7/S-8, M-6/M-7, §10 validation experiments, G-4.

Full findings with evidence: `reviews/LOR_PROTOCOL_REVIEW.md` (HF) and `docs/audit-items.md`.

## Latest revisions

| Item | Value |
|------|-------|
| Latest GitHub commit | branch `fix/privacysim-pre-smoke` @ `d053f76` (corrections; see `git log -1`); main @ `745939a` before merge |
| Latest Hugging Face revision | `3e6c827` at last write; G3 sync follows (see `git log -1` on the dataset repo) |
| Latest audit/run ID | E-022 / `run-20261201-ma01` (frozen); **E-023/E-024** = G3 corrections + cost gate; no GPU run exists |
| Experiments completed | **none** — no inference, no GPU, no accuracy number exists |

## Next exact action

1. **USER approvals (two):** (a) approve uploading the validation export (56,400 pseudonymous per-question rows, sha256 2709fc23...) to the private repo \saaga/privacysim-g5-validation\; (b) choose the reviewer access path for Lor (see validation/G5_ROLE_ASSIGNMENTS.md: user-linked HF account / scoped token / public-aggregate fallback).
2. **Kilo (after approvals):** upload the export + manifest to the private repo with checksums recorded in validation/G5_EVIDENCE_INDEX.md; hand the reviewers their briefs; collect G5_LOR_VALIDATION.md and G5_MLINTERN_VALIDATION.md; reconcile into reports/G5_RECONCILIATION.md.
3. Then G6/publication gate (security review + upstream license decision + final Space).


## Actions requiring user approval

- **G4/G5 remain unapproved** — the measured ≈$22–27 (margin ≈$33–40) projection needs an explicit decision; the G3 approval covered only the ≤$5 smoke.
- Raising the Workspace usage budget above $5 for G4 runs is a user dashboard action.

## Recovery notes

- Resume procedure: read PROJECT_STATE → GATE_LEDGER → EXECUTION_LOG tail → DECISION_LOG → source_manifest; verify actual revisions; resume only from "Next exact action".
- Failed attempts preserved: E-016 (Trackio), E-022 runs A/B, E-024 (cost verification), E-025 (financial gate), E-026/E-027 sub-attempts (cwd, encoding, lock header, resolver conflict, .remote() calls, data_image harness fetch, incomplete-prep cleanup, blob-hash manifest, flashinfer nvcc, local_of inversion) — each with cause and fix; none hidden.
- The workspace retains: budget $5 + spend limit $0 (raise for G4 is a user action); volumes `privacysim-work` (run artifacts incl. the 54 GB model snapshot) and `privacysim-hf-cache`; the smoke's per-row outputs stay private on the volume.
