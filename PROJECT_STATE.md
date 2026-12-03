# PROJECT_STATE.md

> **Snapshot of 2026-12-03T21:00Z (G6 PASS preserved; G7 STAGED — private Space deployed & tested; licensing implemented; public release + submission NOT approved).** Maintained by Kilo. GitHub is the canonical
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
- **Phase:** **G5/G6 INDEPENDENT VALIDATION — COMPLETE (2026-12-03).** Both reviewers' frozen artifacts machine-verified and reconciled: Lor's bundle (report sha256 `7d84c7b3…` exact; freeze 2026-12-03T17:10:54Z preserved; published byte-identical to the private repo `saaga/privacysim-g5-validation` @ `769e8c10…`, 17/17 readback) and ML Intern's frozen aggregate (`saaga/g5-ml-intern-reconstruction` @ `c4d39fb3…`, sha256 `897fde3f…` exact; job `6b11a2d29a452457e185f831` COMPLETED; 12/12 tests re-run locally). Full-precision three-way agreement on all core statistics (mean gain +2.1491229324562653 pp); Wilcoxon discrepancies root-caused (percent-vs-fraction per-user accuracy tie handling; Lor + ML reproduced exactly; Kilo's E-041 statistic delta ≤ 15 rank units recorded as an environment-provenance note); missingness reconciled (30 empty rows = 3 participant-runs, 3 distinct participants); six-run slice-regeneration audit PASS (all six outputs hash-verified against expected prefixes and volume records; slices reconstruct outputs byte-exactly; regenerated slices contain 0 stub rows; 1,000 unique participants per run); per-study gains agree ≤ 3.2e-4 pp; healthcare negative finding preserved (interpretation remains hypothesis-only). Deliverables: `reports/G5_RECONCILIATION.md` + `reports/g5_reconciliation_aggregate.json` + 8 diagnostic JSONs + `metadata/g5_artifact_manifest.json.md`.
- **Current gate:** `G7 PUBLICATION` — **STAGED/PRIVATE (user-approved 2026-12-03)**: licensing implemented (MIT code + CC BY 4.0 docs @ `1f4a3f6`); private Space deployed `Neurips-2026-MLIntern-Repro/privacysim-qwen3-27b-reproduction` @ `335af2a9` (user namespace blocks Gradio Spaces with 402; org namespace used — recorded); deployed==staged byte-identical 25/25; browser QA PASS (6 tabs, frozen numbers verified in DOM, 12 links resolve, 0 console errors, mobile 390px OK); agent traces still pending owner exports (ML Intern Publish Trace / Lor export / Kilo UI export); submission form TBD (rechecked 20:50Z). Earlier prep (E-048): security/privacy audit PASS (working tree + git history scanned; 0 secrets, 0 participant data in public candidates); upstream license audit COMPLETE (author code MIT, dataset CC BY 4.0 + per-study MIT/CC BY/CC0/MIT/CC BY, model Apache 2.0, paper cite-only); trace inventory + log manifest + draft submission record written; hackathon requirements recorded from the org page (2026-12-03: one public Space per paper, code/env/results/logs/verdict/trace, PII scrub, deadline Dec 13). **Public release, Space visibility switch, and hackathon submission remain NOT approved — user inspects the deployed private Space next.**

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

1. **USER approvals (four) for G7:** (a) license decision for our original code/reports (MIT or CC BY 4.0 recommended) + ship upstream notices (MIT author code / CC BY dataset + per-study / Apache 2.0 model); (b) create the private staging Space `saaga/privacysim-qwen3-27b-reproduction` from the staged candidate; (c) export agent session traces (ML Intern Publish Trace, Lor export, Kilo UI export); (d) after review, switch Space public + submit when the form appears (TBD as of 2026-12-03).
2. Re-check the submission form link before submission; re-verify Space config with the release-candidate manifest.


## Actions requiring user approval

- **G7 approvals (four):** license decision; Space creation (private staging first); agent-trace exports; public switch + submission after review. (G4/G5/G6 approvals are complete and preserved in history.)

## Recovery notes

- Resume procedure: read PROJECT_STATE → GATE_LEDGER → EXECUTION_LOG tail → DECISION_LOG → source_manifest; verify actual revisions; resume only from "Next exact action".
- Failed attempts preserved: E-016 (Trackio), E-022 runs A/B, E-024 (cost verification), E-025 (financial gate), E-026/E-027 sub-attempts (cwd, encoding, lock header, resolver conflict, .remote() calls, data_image harness fetch, incomplete-prep cleanup, blob-hash manifest, flashinfer nvcc, local_of inversion) — each with cause and fix; none hidden.
- The workspace retains: budget $5 + spend limit $0 (raise for G4 is a user action); volumes `privacysim-work` (run artifacts incl. the 54 GB model snapshot) and `privacysim-hf-cache`; the smoke's per-row outputs stay private on the volume.
