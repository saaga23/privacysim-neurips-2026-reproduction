# G5 — Independent Validation Plan

**Status:** workspace prepared; reviewers not yet started. **No re-scoring or
independent statistical validation has begun.**

## Purpose

Two independent agents re-derive the G4 scientific result from the persisted
run outputs, without access to Kilo's analysis code paths, and report their own
verdict. This is gate G6's prerequisite (independent validation before
publication).

## Ground rules

1. Reviewers work from the **validation export** (pseudonymous per-question
   rows) plus the pinned author scorer — not from Kilo's per-row aggregates —
   so their statistics are computed from independent inputs.
2. The authors' scorer (`src/evaluation.py` @ `2429c8a1…`) is the scoring
   reference. Reviewers may re-implement parsing/mapping checks but the
   official numbers come from the unmodified scorer.
3. Both references are evaluated separately: **v1 official criterion**
   (34.53 / 36.41 / +1.88) and **v2 current paper** (34.54 / 37.03 / +2.49).
4. Pre-registered falsification rule (unchanged): falsified iff mean gain ≤ 0
   or mean gain ≤ 2 × SD_run over k = 3 seeds.
5. Non-robustness, invalid-experiment and inconclusive categories are
   reported separately from formal falsification (see `docs/methodology.md`).
6. No reviewer edits the protocol, the statistics script or the gate ledger.
   Findings are filed as reports under `reports/` (GitHub) with a clear
   accept/reject/needs-work verdict.

## Deliverables

| Reviewer | Deliverable | Location |
|----------|-------------|----------|
| Lor | Independent re-score of the six runs + scientific assessment | `reports/G5_LOR_VALIDATION.md` (HF + GitHub mirror) |
| ML Intern | Independent statistical reconstruction (means, SDs, CIs, Wilcoxon) + discrepancy report vs Kilo's numbers | `reports/G5_MLINTERN_VALIDATION.md` |
| Kilo | Evidence coordination, integrity verification, reconciliation summary | `reports/G5_RECONCILIATION.md` |

## Steps

1. User approves the validation dataset export (privacy review below).
2. Kilo uploads the export + manifest to the private HF dataset repo
   `saaga/privacysim-g5-validation` and records checksums in
   `validation/G5_EVIDENCE_INDEX.md`.
3. Reviewers access the export per their access paths (see
   `G5_ROLE_ASSIGNMENTS.md`) and produce their deliverables.
4. Kilo reconciles; discrepancies are resolved on the evidence, not by
   authority; unresolved discrepancies block G6.

## Privacy review status

**PENDING USER APPROVAL.** The export was built locally with checksums; it has
not been uploaded anywhere. Field classification and the privacy gate are
documented in `G5_ROLE_ASSIGNMENTS.md` §privacy and the export manifest
(`g5_export_manifest.json`, sha256 recorded at approval time). The proposed
destination is the private HF dataset repo `saaga/privacysim-g5-validation`
(already created, private, empty).
