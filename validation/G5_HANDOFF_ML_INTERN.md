# G5 handoff — ML Intern: independent statistical reconstruction

**Status: READY — your session's read access to the private validation repo is
verified (2026-12-03). Start when ready.**

## Your task

Independently reconstruct the G4 statistics from the validation export — do
not reuse Kilo's analysis script (`g4_stats.py`); write your own from the raw
export and compare.

1. Recalculate per-seed, per-arm accuracy (all 1,000 participants; the
   authors' tolerance-accuracy semantics: exact match on Likert scales,
   ±15 points on the 0–100 chatbot scale — `DOMAIN_SCORE_RANGE`, not the
   101 option count).
2. Recalculate the persona gains per seed, the mean gain and the between-seed
   SD over k = 3 seeds.
3. Reproduce the paired, study-stratified participant bootstrap (5,000
   resamples, participants resampled within study) per seed and the pooled
   per-seed Wilcoxon signed-rank tests.
4. Verify the per-study results and the strict-denominator sensitivity.
5. Compare your calculations with `reports/g4_report.md` and
   `reports/g4_statistics.json`; report every discrepancy with evidence.

## Data

- Validation export: private HF dataset
  `saaga/privacysim-g5-validation` → `g5_validation_cases.csv`
  (56,400 per-question rows: case_id, participant_pseudonym, study,
  question_id, arm, seed, run_id, gt_value, gt_raw_label, model_value,
  model_answer_token, parse_ok, model_mapped, gt_mapped).
- Pinned scorer for semantics: `james-flemings/PrivacySIM` @
  `2429c8a1b98d392cb0539ab0dbb49621112c2c74`, `src/evaluation.py`.
- References: v1 official claim row (34.53 / 36.41 / +1.88); current paper v2
  (34.54 / 37.03 / +2.49). Pre-registered rule: falsified iff mean gain ≤ 0 or
  ≤ 2 × SD_run.

## Deliverable

`reports/G5_MLINTERN_VALIDATION.md` — your independently computed numbers,
the comparison table vs Kilo's report, and a clear
accept/reject/needs-work verdict. File it in the shared repository (or hand
the text to Kilo to commit on your behalf).

Do not modify the original experiment outputs or the protocol.
