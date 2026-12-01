# Audit items

Open items found while reviewing the reproduction artifacts and the authors'
scorer. Each item records what was checked, what was found, and its status.

## 1. Chatbot scale width: 100 (±15), not 101 (±15.15) — RESOLVED in scripts, corrected in docs

**Check.** The original scorer at the pinned commit
(`src/evaluation.py` @ `2429c8a1b98d392cb0539ab0dbb49621112c2c74`) defines two
separate mappings:

- `DOMAIN_SCORE_RANGE["llm chatbot"] = 100.0` — used for the tolerance:
  `tolerance = TOLERANCE_FRACTION × DOMAIN_SCORE_RANGE[domain]` →
  **0.15 × 100 = ±15 points** (TOLERANCE_FRACTION = 0.15).
- `DOMAIN_OPTION_COUNT["llm chatbot"] = 101` — the number of discrete options
  (0..100); **not** used in the tolerance computation.

**Finding.** The Hugging Face reproduction README stated per-domain tolerances
derived from the option-count mapping (e.g. "llm chatbot 101: 15.15"), which is
not what the scorer computes. The correct tolerance is **±15**, not ±15.15.

**Impact on scripts: none.** `scripts/analyze.py` imports `DOMAIN_SCORE_RANGE`
and `TOLERANCE_FRACTION` from the authors' scorer and computes tolerances from
them (0.15 × 100 = 15.0), so the code was always correct. The error was
documentation-only and is corrected in this repository's README.

**Note on the Likert domains:** the same README table used option counts
(5 → 0.75) where the scorer uses score ranges (4.0 → 0.6). Both are < 1, so
integer Likert steps require an exact match either way; no practical effect.
Listed here for completeness.

## 2. All reproduction scripts are untested — OPEN

`scripts/audit_manifest.py`, `scripts/smoke50.py`, `scripts/analyze.py`,
`scripts/privacysim_run.sh`, `scripts/modal_app.py` have never been executed.
No inference has run and no accuracy number exists. The first execution of any
of these is part of a later gate, not this workspace setup.

## 3. Author dataset `sampled` composition is an expectation, not a verified fact — OPEN

The 200-per-study composition comes from the authors' `finalize_dataset`
(`sample(n=200, random_state=42)` per study) and is what the manifest audit is
designed to certify. It must not be treated as verified until
`scripts/audit_manifest.py` passes on the pinned dataset.

## 4. Upstream license review — OPEN

Upstream author code is MIT; the author dataset is CC BY 4.0 with per-study
source licenses (MIT, MIT, CC0 1.0, CC BY 4.0, CC BY 4.0 — see the author
dataset's `THIRD_PARTY_LICENSES.md`). No license is added to this repository
until that review concludes how these combine for derived reproduction code.
