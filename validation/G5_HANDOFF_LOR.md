# G5 handoff — Lor: independent re-scoring

**Status: WAITING FOR ACCESS SETUP (one user action, below). Do not start the
re-score until your private-repo access has been tested.**

## Your task

Independently re-score the six G4 arm/seed runs of the PrivacySIM reproduction
and produce your own scientific assessment.

1. Re-score all six runs (arms `none` and `euau`, seeds 42/43/44, 1,000
   participants each) using the pinned original scorer:
   `james-flemings/PrivacySIM` @ `2429c8a1b98d392cb0539ab0dbb49621112c2c74`,
   `src/evaluation.py` (`parse_user_responses`, `parse_final_answers`,
   `map_value`, `evaluate_single_row`) — unmodified.
2. Independently reconstruct participant-level and aggregate results
   (per-study and pooled accuracy per arm per seed).
3. Compute the persona gains per seed, the mean gain and the between-seed SD
   over k = 3 seeds. Apply the pre-registered rule: falsified iff mean gain ≤ 0
   or mean gain ≤ 2 × SD_run.
4. Compare against BOTH references separately: v1 official claim row
   (34.53 / 36.41 / +1.88) and current paper v2 (34.54 / 37.03 / +2.49).
5. Report discrepancies vs Kilo's reported numbers
   (`reports/g4_report.md`, `reports/g4_statistics.json`) with evidence, and
   your own accept/reject/needs-work verdict.

## Data

- Validation export (pseudonymous per-question rows, 56,400 rows): private HF
  dataset `saaga/privacysim-g5-validation` → `g5_validation_cases.csv`
  (+ `g5_export_manifest.json` with the field classification and checksums).
- Case IDs are stable across arms and seeds (pairing preserved). The
  UUID→pseudonym mapping is deliberately not in the export.

## Access (user action required before you start)

The repo is private. The user creates a **fine-grained token scoped to
`saaga/privacysim-g5-validation`, permission READ only** (Hugging Face
Settings → Access Tokens), and connects it inside YOUR credential mechanism —
never pasted into a conversation. Test after connecting: read
`g5_validation_cases.csv` from the private repo. If your HF integration only
accepts broad account-level access, STOP and report it — no broader access
will be granted as a workaround.

## Deliverable

`reports/G5_LOR_VALIDATION.md` — your independent numbers, your comparisons
vs v1/v2 and vs Kilo's report, your verdict. File it via the shared
repository (or hand the text to Kilo to commit on your behalf).
