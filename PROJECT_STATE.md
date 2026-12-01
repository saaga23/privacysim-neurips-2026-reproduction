# PROJECT_STATE.md

> **Snapshot of 2026-12-01T22:30Z (G2 passed).** Maintained by Kilo. GitHub is the canonical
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

- **Phase:** PRE-SMOKE CORRECTIONS — applying Lor review §9 items 5–11 (thinking config, verdict rules, repeated runs, output persistence, smoke scope) before the GPU smoke test.
- **Current gate:** `G3 SMOKE_TEST` — **BLOCKED** on P0-1 (thinking) and P0-5 (output persistence) until the pre-smoke corrections are applied and a cost projection exists. G2 MANIFEST_AUDIT **PASSED** (2026-12-01, E-022).

## Completed

- **G0 RESEARCH — PASS** (2026-11-30): claim verified in the official list (`Neurips-2026-MLIntern-Repro/papers` row 413 of 1,046); paper, author code, author dataset pinned.
- **G1 PROTOCOL_REVIEW — PASS** (2026-12-01): Lor's independent review received, saved verbatim to the HF repo (`reviews/LOR_PROTOCOL_REVIEW.md`, sha256 `b8e72744f996b51cdc59ba79f67340aaef032b120e7d26da6ca1c505c9954118`), linked, and its 5 P0 blockers recorded. Verdict: *ready after specified corrections*.
- **G2 MANIFEST_AUDIT — PASS** (2026-12-01, execution E-022): all six pre-audit corrections (D-1, D-2, D-3 pre-declared, D-4, D-5, R-2, R-3) applied on branch `fix/privacysim-pre-audit`; audit ran on the pinned dataset revision with **27/27 checks passed, 0 findings** — mappable ground truth 9,400/9,400 exactly, uuid5 derivation 1,000/1,000, prompts byte-equal to the authors' builder, two-arm join exact. Evidence: HF `outputs/manifest/E-022-manifest-audit/` (`manifest_audit.json` + `manifest_audit.md`).
- Workspace infrastructure (2026-11-30 → 2026-12-01): GitHub repo created and organised; HF dataset restructured (metadata/, manifests/, audits/, smoke-tests/, experiments/, reports/, agent-traces/); HF bucket created and write-verified; Trackio project registered with metrics schema; Modal volumes/secrets/spending inspected; cross-service connectivity verified.
- Scale-tolerance audit: chatbot width **100 → tolerance ±15**, not ±15.15 (author scorer verified at pinned commit; documentation corrected; scripts unaffected).

## In progress

- None (corrections applied and audited; pre-smoke corrections are the next task, not yet started).

## Blocked tasks

| Blocker | Why | Evidence |
|---------|-----|----------|
| Pre-smoke corrections (code) | review §9 items 5–11: P0-1 thinking config as primary (M-1), P0-2/P0-4 verdict rules + k ≥ 3 seeds, P0-5 Modal output persistence (R-1) + harness pinning (R-4), smoke redesign 100–200 prompts full-flag no-accuracy (R-5/R-6), cost re-derivation (R-7) | `reviews/LOR_PROTOCOL_REVIEW.md` §9 |
| G3 SMOKE_TEST | needs the pre-smoke corrections + measured-throughput projection; GPU work requires user approval | gate ledger |
| G4 COST_APPROVAL | ceilings must be re-derived from a thinking-on smoke (R-7) | review §9 item 11 |
| G5 FULL_EXPERIMENT | all five P0s must be resolved; k ≥ 3 seeded runs required (P0-4) | review §8 |
| G6 / G7 | need a completed run + verdict | — |

## Open findings

**P0 (experiment-blocking, from Lor review §8) — all open:**
1. **P0-1** thinking disabled + 1,024-token cap → not the Table 3 configuration.
2. **P0-2** fixed "~3 pp" falsification band; overlapping verdict rules.
3. **P0-3** v1/v2 target values unresolved → both now pre-registered in `metadata/claim.json` (preserved; not resolved).
4. **P0-4** no repeated runs planned → k ≥ 3 seeds required.
5. **P0-5** Modal `full()` outputs lost to ephemeral storage (confirmed in code; correction not yet applied).

**P1 (open, review §4/§5/§6/§7/§11):** M-3, M-4, M-5, R-4, R-5, R-6, R-7, S-3, S-4, S-5, S-6, G-1, G-2, G-3. **Resolved by the corrections task (2026-12-01):** D-1, D-2, R-2, R-3 (+ pre-declaration of D-3 as D-013; D-4/D-5 promoted into the audit as fatal checks). M-2 becomes moot once P0-1's thinking fix lands.

**P2:** D-3 (pre-declared as D-013), M-6, M-7, R-8, R-9, S-7, S-8, §10 validation experiments, G-4.

Full findings with evidence: `reviews/LOR_PROTOCOL_REVIEW.md` (HF) and the review-linked audit items in GitHub `docs/audit-items.md`.

## Latest revisions

| Item | Value |
|------|-------|
| Latest GitHub commit | see `git log -1` (branch `fix/privacysim-pre-audit` holds the corrections; control-docs lineage: `e400769` → `57a14dc` → corrections commits) |
| Latest Hugging Face revision | `260a8d4` at last write; memory sync follows this task (see `git log -1` on the dataset repo) |
| Latest audit/run ID | **E-022 / run `run-20261201-ma01`** — manifest audit (27/27 checks, 0 findings); Trackio infra run `0c157592b40a4eceb519579a8f3fa44a` |
| Experiments completed | **none** — no inference, no GPU, no accuracy number exists |

## Next exact action

1. Apply review §9 items 5–11 (pre-smoke corrections) on a `fix/privacysim-pre-smoke` branch: P0-1 thinking config as primary; P0-2/P0-4 verdict-rule rewrite + k ≥ 3 seeds; P0-5 Modal output persistence (R-1) + harness pinning (R-4); smoke redesign (R-5/R-6); cost re-derivation (R-7). Record each as a DECISION_LOG entry.
2. Then propose **G3 SMOKE_TEST** (GPU, Modal or HF Jobs) with a cost projection — requires explicit user approval before any paid workload.

## Actions requiring user approval

- Approval before any GPU/M paid workload (smoke test) — required by the gates regardless.
- Lor §9 item 12 (author-query GitHub issue) — optional, needs user go-ahead.
- (Consumed 2026-12-01: approval to modify implementation scripts for the pre-audit corrections — used; further modifications for §9 items 5–11 are within the same class but a fresh go-ahead is polite since the thinking-config change alters the experiment configuration.)

## Recovery notes

- Resume procedure: read PROJECT_STATE → GATE_LEDGER → EXECUTION_LOG tail → DECISION_LOG → source_manifest; verify actual revisions (they may have moved); resume only from "Next exact action".
- Failed attempts are preserved: E-016 (Trackio), E-022 runs A/B (audit reconstruction bugs; documented in the audit evidence `.md`), the audit data build is reproducible from the pinned revision + hashes in `metadata/source_manifest.json`.
- The five P0s are **experiment blockers**, kept separate from the pre-smoke corrections (P1) in the ledger.
