# PROJECT_STATE.md

> **Snapshot of 2026-12-01T22:45Z.** Maintained by Kilo. GitHub is the canonical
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

- **Phase:** PRE-AUDIT CORRECTIONS — applying Lor review §9 items 1–4 before the CPU manifest audit.
- **Current gate:** `G2 MANIFEST_AUDIT` — **BLOCKED** until the pre-audit corrections are applied. GPU gates remain blocked on the five P0s.

## Completed

- **G0 RESEARCH — PASS** (2026-11-30): claim verified in the official list (`Neurips-2026-MLIntern-Repro/papers` row 413 of 1,046); paper, author code, author dataset pinned.
- **G1 PROTOCOL_REVIEW — PASS** (2026-12-01): Lor's independent review received, saved verbatim to the HF repo (`reviews/LOR_PROTOCOL_REVIEW.md`, sha256 `b8e72744f996b51cdc59ba79f67340aaef032b120e7d26da6ca1c505c9954118`), linked, and its 5 P0 blockers recorded. Verdict: *ready after specified corrections*.
- Workspace infrastructure (2026-11-30 → 2026-12-01): GitHub repo created and organised; HF dataset restructured (metadata/, manifests/, audits/, smoke-tests/, experiments/, reports/, agent-traces/); HF bucket created and write-verified; Trackio project registered with metrics schema; Modal volumes/secrets/spending inspected; cross-service connectivity verified.
- Scale-tolerance audit: chatbot width **100 → tolerance ±15**, not ±15.15 (author scorer verified at pinned commit; documentation corrected; scripts unaffected).

## In progress

- None (this session created the project-memory records; corrections task is next).

## Blocked tasks

| Blocker | Why | Evidence |
|---------|-----|----------|
| Pre-audit corrections (CPU) | review §9 items 1–4: pin dataset revision in data stages (D-1), fix `analyze.py` import/path (R-2) and script locations (R-3), count mappable ground truth (D-2), uuid5 namespace (D-4), per-row facet checks (D-5) | `reviews/LOR_PROTOCOL_REVIEW.md` §9 |
| G2 MANIFEST_AUDIT | blocked until corrections applied | gate ledger |
| G3 SMOKE_TEST | P0-1 (thinking must be on, 32,768 tokens) + P0-5 (Modal output persistence) | review §8 |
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

**P1 (pre-audit corrections, review §4/§5/§6/§7/§11):** D-1, D-2, M-2→moot after P0-1 fix, M-3, M-4, M-5, R-2, R-3, R-4, R-5, R-6, R-7, S-3, S-4, S-5, S-6, G-1, G-2, G-3.

**P2:** D-3, D-4, D-5, M-6, M-7, R-8, R-9, S-7, S-8, §10 validation experiments, G-4.

Full findings with evidence: `reviews/LOR_PROTOCOL_REVIEW.md` (HF) and the review-linked audit items in GitHub `docs/audit-items.md`.

## Latest revisions

| Item | Value |
|------|-------|
| Latest GitHub commit (control docs) | `89b2e01` (bootstrap `ac53e65` + execution-log addition; `git log -1` is authoritative) |
| Latest Hugging Face revision | `b5a21dba7e22bb74965cbeb56742f4f12b76facd` (schema docs); memory files mirrored next |
| Latest audit/run ID | Trackio `schema-registration` run `0c157592b40a4eceb519579a8f3fa44a` (infra; no experiment run exists) |
| Experiments completed | **none** — no inference, no GPU, no accuracy number exists |

## Next exact action

1. Apply review §9 items 1–4 (pre-audit corrections) to `scripts/audit_manifest.py`, `scripts/analyze.py`, `scripts/privacysim_run.sh`, `scripts/modal_app.py` on GitHub; record decision in `docs/DECISION_LOG.md`; update `metadata/source_manifest.json` hashes.
2. Then run **G2 MANIFEST_AUDIT** (CPU, ~1 min, ≈ $0) and record evidence per §26.

## Actions requiring user approval

- **Approval to modify the implementation scripts** for the pre-audit corrections (the prior task explicitly forbade modifications; the corrections change code, not methodology).
- Approval before any GPU/M paid workload (smoke test) — required by the gates regardless.
- Lor §9 item 12 (author-query GitHub issue) — optional, needs user go-ahead.

## Recovery notes

- Resume procedure: read PROJECT_STATE → GATE_LEDGER → EXECUTION_LOG tail → DECISION_LOG → source_manifest; verify actual revisions (they may have moved); resume only from "Next exact action".
- Failed Trackio registration attempts are preserved in the execution log and were resolved via a space restart + direct bucket-DB write (see EXECUTION_LOG E-014..E-017 and `docs/DECISION_LOG.md` D-010).
- The five P0s are **experiment blockers**, kept separate from the pre-audit corrections (P1) in the ledger.
