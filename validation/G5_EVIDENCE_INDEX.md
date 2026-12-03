# G5 — Evidence index

Every artifact a reviewer needs, with its identifier and checksum. Repository
references and pinned revisions only — no duplicated project copies.

## Canonical references

| Item | Reference | Verification |
|------|-----------|--------------|
| GitHub repository | https://github.com/saaga23/privacysim-neurips-2026-reproduction | HEAD `bbc683f` (G4 PASS state) |
| HF artifacts repo | https://huggingface.co/datasets/saaga/privacysim-repro | HEAD `cb9405c` |
| Pinned author code | https://github.com/james-flemings/PrivacySIM @ `2429c8a1b98d392cb0539ab0dbb49621112c2c74` | GitHub API verified |
| Pinned model | `Qwen/Qwen3.5-27B` @ `81a287ca484a5e71148f5beb7f367bb5286d70f9` | Hub API verified |
| Pinned dataset | `jamesflemings/PrivacySIM` @ `5de159f00bfac2ca2e7f4a50698ead7baf16d6bd` | Hub API verified |
| Trackio project | Space `Neurips-2026-MLIntern-Repro/privacysim-trackio`, project `PrivacySIM-Reproduction` | 8 runs (schema-registration + smoke + six G4 runs), all verified via the space read-API |

## Six final G4 runs (authors' scorer evaluation, per-run)

| Run ID | Seed | Arm | outputs sha256 (Modal volume record) | Rows |
|--------|------|-----|--------------------------------------|------|
| `run-20261202-full-none-s42` | 42 | none | `163a0644…` | 1,000/1,000 |
| `run-20261202-full-euau-s42` | 42 | Eu+Au | `7ac38b7a…` | 1,000/1,000 |
| `run-20261202-full-none-s43` | 43 | none | `01ffa5d2…` | 1,000/1,000 |
| `run-20261202-full-euau-s43` | 43 | Eu+Au | `c0324956…` | 1,000/1,000 |
| `run-20261202-full-none-s44` | 44 | none | `da7e38d7…` | 1,000/1,000 |
| `run-20261202-full-euau-s44` | 44 | Eu+Au | `bf031df6…` | 1,000/1,000 |

The three regenerated slices (euau-s42 slice 2, none-s44 slice 2, euau-s44
slice 1) are the versions inside these final outputs — verified: the recovered
outputs.csv sha256 values match the Modal volume records exactly (2026-12-03).

## Per-run evaluation artifacts (Modal volume, private)

`/runs/<run_id>/evaluation_summary.csv` (authors' scorer output),
`per_row_accuracy.csv` (per-user), `paired_analysis.json`, `run_meta.json`
(config + revisions + wall time + outputs sha256), `outputs_sha256.txt`.
Backed up to the private bucket `saaga/privacysim-private/runs/…`
(re-synced 2026-12-03 after slice recovery).

## Validation export (LOCAL ONLY pending user approval)

| Item | Value |
|------|-------|
| File | `g5_validation_cases.csv` (local: `privacysim-audit-work/g5_export/`) |
| Rows | 56,400 (6 runs × 9,400 questions) |
| Participants | 1,000 (pseudonymous; stable case IDs preserve arm/seed pairing) |
| Destination (after approval) | private HF dataset `saaga/privacysim-g5-validation` (created, private, empty) |
| sha256 | `2709fc23a638cede…` (full value frozen at upload time in the upload commit) |
| Manifest | `g5_export_manifest.json` (field classification + provenance) |
| UUID mapping | `uuid_mapping_PRIVATE.json` — **never uploaded, Kilo only** |

## Kilo's G4 statistics (comparison target, not reviewer input)

`reports/g4_statistics.json` (GitHub `bbc683f`): mean gain +2.1491 pp,
SD_run 0.3489, 2×SD 0.6979, gains +1.81/+2.13/+2.51, bootstrap CIs and
Wilcoxon per seed. Reviewers re-derive these from the export and report
discrepancies vs these numbers.

## Trackio aggregate records (verified 2026-12-03)

| Run | Trackio run UUID | status |
|-----|------------------|--------|
| schema-registration | `0c157592b40a4eceb519579a8f3fa44a` | completed |
| workspace smoke (`run-20261202-smk42`) | `bf442491540143ceab610ad2f3700f2e` | completed |
| none-s42 | `c28426fe878f4a8790b7d8c94d90a440` | completed |
| euau-s42 | `c6284e816fcf4c559a4ec7800022d061` | completed |
| none-s43 | `fb9ba58fa61844c79db2345280649028` | completed |
| euau-s43 | `8e1e7cd63eea4b29ba52814b58879f8a` | completed |
| none-s44 | `04ffed10b0324e2bb609271a7ae81348` | completed |
| euau-s44 | `f5c015e4c6624cfdae096286d86ac81e` | completed |

## Reports (deliverables of G5)

- `reports/G5_LOR_VALIDATION.md` — Lor (to be produced)
- `reports/G5_MLINTERN_VALIDATION.md` — ML Intern (to be produced)
- `reports/G5_RECONCILIATION.md` — Kilo (after reviewers report)
