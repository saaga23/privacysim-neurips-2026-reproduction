# PROJECT_STATE.md

> **Snapshot of 2026-12-02T11:05Z (G3 corrections done; smoke BLOCKED on financial verification).** Maintained by Kilo. GitHub is the canonical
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

- **Phase:** G3 EXECUTION — all pre-smoke corrections implemented and locally verified (branch `fix/privacysim-pre-smoke` @ `d053f76`); **the GPU smoke test is BLOCKED on financial-safeguard verification**.
- **Current gate:** `G3 SMOKE_TEST` — **BLOCKED**: Modal promotional-credit balance and overage protection could not be verified from any available interface (CLI billing report = costs only; SDK exposes no credit endpoint; dashboard requires a login session we do not hold and credentials must not be requested). Pricing IS verified: A100-80GB $0.000747/s ≈ $2.69/h (modal.com/pricing, 2026-12-02). Per the task's hard-stop rule the GPU launch must not proceed until the user verifies credits ≥ ceiling (with 1.5× margin) and rules out cash overage. G2 MANIFEST_AUDIT remains **PASS** (2026-12-01, E-022) with frozen evidence.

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
| **G3 SMOKE_TEST (GPU)** | Modal credit balance + overage protection unverifiable; zero out-of-pocket exposure cannot be guaranteed | E-024 (CLI report empty of credits; SDK has no credit endpoint; dashboard login-gated) | User verifies credits ≥ $5-equivalent headroom and either confirms a spend limit/budget or accepts exposure; then `modal run scripts/modal_app.py --stage prep --seed 42` followed by `--stage smoke --seed 42` |
| G4 COST_APPROVAL | ceilings must be re-derived from the measured thinking-on smoke (R-7); pre-smoke estimate only (E-024) | review §9 item 11 | after G3 runs |
| G5 FULL_EXPERIMENT | needs G4 approval; orchestration implemented (P0-4) | gate ledger | separate approval |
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

1. **USER:** verify the Modal account's promotional-credit balance (dashboard → settings/billing) and either confirm a spend limit/budget exists or accept the bounded exposure (worst case at the 3,600 s smoke timeout ≈ $2.69 GPU + ≈ $0.64 CPU/memory ≈ **$3.33 ≤ $5 ceiling**; 1.5× margin applied in estimates). Report the verified numbers to Kilo.
2. **Kilo (after user confirmation):** `modal run scripts/modal_app.py --stage prep --seed 42` (CPU: provenance, dataset, prompts, stratified 200-prompt sample, model snapshot + weight hashes), then `--stage smoke --seed 42` (GPU, timeout 3,600 s). Evidence per §26; Trackio aggregates logged locally post-run via the verified path.
3. Cost projection for G4 re-derived from measured smoke numbers (R-7); separate approval before any full run.

## Actions requiring user approval

- **G3 GPU launch is BLOCKED pending user-side financial verification** (credits + overage rule-out) — no amount of further code work substitutes for it.
- G4/G5 remain unapproved; the full run must not be launched under this approval.
- Lor §9 item 12 (author-query GitHub issue) — optional, needs user go-ahead.

## Recovery notes

- Resume procedure: read PROJECT_STATE → GATE_LEDGER → EXECUTION_LOG tail → DECISION_LOG → source_manifest; verify actual revisions (they may have moved); resume only from "Next exact action".
- Failed attempts are preserved: E-016 (Trackio), E-022 runs A/B, E-024 cost-verification attempts (documented, not resolved).
- The smoke design (200 prompts, thinking config, slice resume, author-probe) is ready in `scripts/modal_app.py`; the only missing piece is the financial green light. G2 evidence stays frozen; G5 orchestration is implemented but never executed.
