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

## Validation export (UPLOADED — user-approved 2026-12-03; visibility issue resolved; ML Intern's frozen reconstruction @ `c4d39fb3…` verified 2026-12-03, aggregate sha256 `897fde3f…b145`; Lor's frozen bundle published to `independent_reviews/lor/` @ `769e8c10`, readback-verified 17/17)

| Item | Value |
|------|-------|
| Original repo | private HF dataset `saaga/privacysim-g5-validation` @ `769e8c10cf7aa7985af5c04f4ced0f3416a50f22` (upload commits `d46594dd`/`3481da1c`/`e9de801` + Lor evidence publication `769e8c10` verified in history) |
| Mirror for ML Intern | `saaga/g5-ml-intern-reconstruction` @ `validation_input/g5_validation_cases.csv` (server-side Xet copy; repo private) |
| File | `g5_validation_cases.csv` |
| Rows | 56,400 (6 runs × 9,400 questions) |
| Participants | 1,000 (pseudonymous; stable case IDs preserve arm/seed pairing) |
| sha256 (download-back verified from BOTH locations) | `2709fc23a638cedef96f0608654a16f7f1f78788f784dc940e749d4bec22f203` |
| Manifest | `g5_export_manifest.json` (field classification + provenance) |
| UUID mapping | NOT uploaded (Kilo-local + private bucket only) |

**Visibility resolution (2026-12-03, E-045):** the export was always present and
downloadable in the original private repo (fresh authenticated readback
verified). ML Intern's 404 was an unauthenticated/other-identity read — private
repos are invisible without saaga-authorized credentials. The mirror into ML
Intern's own repo (where its session demonstrably has access) removes the
blocker without any permission expansion.

