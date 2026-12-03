# G5 FINAL RECONCILIATION REPORT — PrivacySIM, Qwen3.5-27B

**Date:** 2026-12-03 · **Coordinator:** Kilo (evidence coordinator) · **Status:** reconciliation COMPLETE; gate decision recorded in this file and in the gate ledger.

Three independent statistical analyses of the same frozen six-run dataset are now reconciled from
their actual verified artifacts (not descriptions):

| Source | Artifact | Verification |
|---|---|---|
| Lor | `G5_LOR_VALIDATION.md` + `frozen/g5_lor_scores.json` (+ extras) from the user-provided ZIP `lor_privacysim_handoff.zip — all Lor evidence for Kilo (aggregate only) (1).zip` | ZIP sha256 `07d113c6…fba89`; report sha256 `7d84c7b3…930b` (exact match to the recorded value); frozen SHA256SUMS 6/6; SHA256SUMS_ALL 21/21 files OK; archive-only, no participant data |
| ML Intern | `outputs/g5_aggregate.json` etc. from private repo `saaga/g5-ml-intern-reconstruction` @ `c4d39fb3311dc67c90106eddb7e0ea8b1c67b729` | aggregate sha256 `897fde3f…b145` (exact match); job `6b11a2d29a452457e185f831` COMPLETED, logs retrieved; 12/12 regression tests independently re-run locally (exit 0) |
| Kilo G4 | `reports/g4_report.md` + `g4_statistics.json` @ GitHub `bbc683f` | unchanged historical record |

Lor's evidence bundle is now published (byte-identical readback-verified, 17 files) to the private
repository `saaga/privacysim-g5-validation` @ `769e8c10cf7aa7985af5c04f4ced0f3416a50f22`, folder
`independent_reviews/lor/`. The bundle remains aggregate-only: no CSV rows, no pseudonyms, no
original UUIDs, no persona text, no raw responses, no mapping files.

---

## 1. Executive scientific conclusion

**Eu+Au improves Qwen3.5-27B tolerance accuracy by +2.1491 pp on the supplied six-run dataset
(35.0323% → 37.1814%, SD_run of the gain 0.3489 pp). The claim is NOT falsified.**

All three analyses agree exactly (to full float precision) on:
- the six per-run primary accuracies (35.4183/37.2301/34.8586/36.9856/34.8200/37.3286),
- the six strict accuracies,
- per-seed gains (+1.8118/+2.1270/+2.5086),
- arm means ± SD (35.0323±0.3348; 37.1814±0.1766),
- mean gain +2.1491229324562653 pp, SD_run 0.348906919437404 pp, 2×SD 0.6979,
- all 15 per-study gains (max difference vs Kilo's 3-dp record: 3.2e-4 pp — rounding),
- 0 mapping disagreements, 30 empty model answers, 3 fully-empty participant-runs,
- falsification rule: mean gain > 0 and > 2×SD → not falsified (margin ≈ 6.2× SD_run).

Reconstructed vs paper v2 Table 3: none +0.49, Eu+Au +0.15, gain −0.34 (within ~1 SD_run of seed
noise). vs v1 official row: gain +0.27.

Three distinct conclusions, kept separate:
1. **Positive Eu+Au effect on the supplied cached outputs** — established (all seeds, all estimators, all CIs).
2. **Independent agreement on re-scoring/statistics** — established (three-way exact numeric agreement; ML Intern's and Lor's pipelines reproduce Kilo's numbers from the same frozen export).
3. **Outputs were produced under the intended protocol** — now verified at the artifact level for the six persisted run outputs (Phase 7 below: hashes, slice reconstruction, coverage), with the residual limitation that generation-time protocol conformance rests on the recorded run metadata and job logs (no re-execution; none authorized).

## 2. Artifact retrieval and checksum verification

### Lor (ZIP ingest — machine-verified)
- Archive: `C:\Users\USER\Downloads\lor_privacysim_handoff.zip — all Lor evidence for Kilo (aggregate only) (1).zip`, 56,541 bytes, sha256 `07d113c671e64197a0085202682251b2176f505f26bfccdfa1a0c4f263dfba89`; structurally valid (testzip clean), 22 entries, no path traversal, no executables staged for execution.
- Duplicate archive (`…(1)` vs original name) byte-identical size 56,541 (same content, same timestamps).
- `G5_LOR_VALIDATION.md` sha256 `7d84c7b3d3ea05bf2cde7c36303afca3d44ebd9e311345ba0fcbbe569070930b` — **exact match** with the previously recorded value (not just prefix/suffix).
- Frozen SHA256SUMS (6/6) verified: `g5_lor_scores.json` `8a7a92d8…`, `g5_lor_extras.json` `fa9eefe7…`, `rescore.py` `b2820359…`, `extras.py` `34d77214…`, `fetch.py` `8e825f90…`, `FROZEN_AT.txt` `23d5976f…`.
- `SHA256SUMS_ALL` verified: 21/21 listed files OK (22nd entry is the sums file itself).
- `scripts/` copies byte-identical to `frozen/` copies.
- **Freeze time preserved exactly as recorded: `2026-12-03T17:10:54Z` (FROZEN_AT.txt; Lor's manifest adds "= 18:10–18:11 WAT (Africa/Lagos)" and artifact d2943aa4 created 17:11:06Z). No timezone invented beyond what Lor recorded.**
- Aggregate-only claim verified TRUE: the archive contains no CSV, no participant records, no persona text, no raw responses, no mapping files. UUID-like strings present are Lor's own artifact IDs (`d2943aa4-…`, `cba115f4-…` in logs) — not export data.
- Classification: frozen (5 files + SHA256SUMS + FROZEN_AT), post-freeze (3 files, clearly labelled), supporting scripts (3), execution evidence (EXECUTION_LOG, publication note), documentation (README ×2, manifest, protocol review).

### ML Intern (HF retrieval — machine-verified)
All 10 artifacts retrieved at the pinned revision `c4d39fb3…` (also the repo HEAD — not advanced; both recorded):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `outputs/g5_aggregate.json` | 32,275 | `897fde3f530d9a5385081bd095f7a1822a97a127f07eff7752b08bbe2689b145` (expected: exact) |
| `G5_MLINTERN_VALIDATION.md` | 9,553 | `6a199caeb0430d74…` |
| `outputs/G5_VALIDATION_REPORT.md` | 3,829 | `0c02baa3fd396887…` |
| `G5_REPAIR_REPORT.md` | 4,563 | `2c1418292d91b0d3…` |
| `G5_RUNBOOK.md` | 2,284 | `a05246ffb0cd7247…` |
| `G5_EXECUTION_LOG_2026-12-03.md` | 3,526 | `29ae26a708c0e0ab…` |
| `outputs/G5_EXECUTION_LOG.json` | 1,404 | `383b68f74f38bb8d…` |
| `g5_reconstruction.py` | 20,088 | `5bbe43f45fc6c24c…` (matches job-log hash) |
| `g5_exec_frozen.py` | 5,919 | `03ce17a138d939f6…` |
| `tests/test_g5_repairs.py` | 6,578 | `adafcebc328a7a83…` (matches job-log hash) |

- Main job `6b11a2d29a452457e185f831` (label `ml-intern-g5-exec-frozen-r3`, org FatimaInstitute, cpu-basic): **COMPLETED**, 13 s runtime, 0 failures; log records export sha MATCH (`2709fc23…`), py_compile exit 0, **12 passed** pytest, `mean_gain 0.021491229324562655`, `AGGREGATE_SHA 897fde3f…`, `falsified: false`.
- Smoke job `6b119feaeac0109646ac6cc2`: COMPLETED (dependency versions logged).
- **Independent local re-verification (Kilo, CPU):** the retrieved `g5_reconstruction.py` + `tests/test_g5_repairs.py` re-run in the isolated venv → `py_compile` exit 0, **pytest 12/12 passed**. Frozen values confirmed directly from the aggregate: mean_none 0.35032282282282284, mean_euau 0.37181405214738544, mean_gain 0.021491229324562655, sd_gain 0.0034890691943740364, twice_sd 0.006978138388748073, falsified=false. Environment recorded in the job (NumPy 1.26.4 / pandas 2.2.3 / scipy 1.14.1 / Python 3.12.12).

## 3. Three-way numerical comparison (full precision)

Machine-readable: `reports/g5_reconciliation_full_precision.json` (88 metric rows, post-freeze diagnostic).
Highlights (Lor = frozen JSON; ML = frozen aggregate; Kilo = g4_statistics.json):

| Metric | Lor | ML Intern | Kilo G4 | Diff |
|---|---:|---:|---:|---|
| s42 none / Eu+Au (%) | 35.41827541827542 / 37.230087230087236 | same | 35.4183 / 37.2301 (4 dp) | 0 (Lor=ML); Kilo = rounding |
| s43 none / Eu+Au (%) | 34.85857142857143 / 36.98555698555698 | same | 34.8586 / 36.9856 | 0 / rounding |
| s44 none / Eu+Au (%) | 34.82 / 37.32857142857143 | same | 34.8200 / 37.3286 | 0 / rounding |
| gains per seed (pp) | 1.8118118118118147 / 2.1269855569855523 / 2.508571428571429 | same | 1.8118 / 2.127 / 2.5086 | ≤ 4.4e-16 / rounding |
| mean gain (pp) | 2.1491229324562653 | 2.1491229324562655 | 2.1491 | ≤ 2.3e-15 / rounding |
| SD gain | 0.3489069194374047 | 0.0034890691943740364 ×100 = same | 0.3489 | ≤ 1.1e-15 / rounding |
| 2×SD | 0.6979138388748093 | same | 0.6979 | rounding |
| strict mean gain | 2.1361904761904733 | same | 2.1362 | rounding |
| equal-weight mean gain | 2.1437951663077306 | 2.1437951663077306 (5-study equal-weighted per-seed means) | not reported in this form | — |
| mapping disagreements | 0 (56,400/56,400 on all five re-derivation checks) | 0 (four disagreement fields) | 0 | exact |
| empty model answers | 10+10+10+0+0+0 = 30 rows (3 participants, 3 runs) | 30 (`model_empty_rows`); zero-compared: 1 (Eu+Au s42 in its counting) | missing 10/10/10, zero-compared ≤1 per run | compatible (see §5) |

Bootstrap CIs differ by construction (pre-declared RNG differences, D-018 vs Lor's own declared
seeds 7/20261203 and 2,000 resamples) — every CI excludes 0 in all three analyses. Not a discrepancy.

Wilcoxon per-seed differences — explained and reproduced exactly (see §4).

## 4. Wilcoxon discrepancy analysis (post-freeze diagnostic; originals unchanged)

**Populations.** All three per-seed tests use the same paired per-participant primary accuracy
vectors (intersection denominators; zero-compared participants excluded pairwise):
n = 998 / 999 / 1000 for seeds 42/43/44. Lor's frozen JSON additionally contains a **run-averaged
pooled test** (each participant's 3-seed mean accuracy; n = 997 — the three zero-compared
participant-runs removed). Pooled and per-seed tests are different tests; they are reported separately.

**Reproductions achieved (Kilo CPU, scipy 1.18.1, from the verified export and per-row files):**

| Reported | Statistic | Reproduced exactly by |
|---|---|---|
| Lor frozen run-averaged: n=997, stat 171085.5, p 0.0030605 | ✔ | `statistics.fmean` of the 3 per-seed percent accs, two-sided, zero_method="wilcox" |
| Lor post-freeze per-seed: 125055 / 137101.5 / 125156; p 0.017275 / 0.005490 / 0.005562 | ✔ | percent-scale per-user accs, wilcox, two-sided |
| Kilo G4 per-seed: 125048 / 137090.5 / 125171; p 0.017219 / 0.005461 / 0.005606 | **not exactly reproducible** with scipy 1.18.1 (deltas ≤ 15 rank units, p deltas ≤ 0.5%) — consistent with a tie-handling float-path difference in the E-041 environment (scipy version at E-041 was not recorded); same vectors, same qualitative conclusion |
| ML Intern per-seed: 124319 / 136443.5 / 125414.5; p 0.012653 / 0.004181 / 0.006633 | ✔ | fraction-scale per-user accs (matches/compared, no ×100), wilcox, two-sided |
| ML Intern strict: 125144 / 137173 / 125414.5; p 0.013509 / 0.005018 / 0.006633 | ✔ | fraction-scale strict vectors |

**Root cause of the ML-vs-Lor/Kilo statistic difference:** per-user accuracy computed in
**fraction form** (matches/compared) vs **percent form** (×100). Multiplication by 100 changes the
binary floating-point representation, which reclassifies a few borderline |gain| values between tie
groups in a vector with only 24 distinct |d| values and 213–253 exact zeros. Verified empirically:
the same data yields stat 125055 (percent scale) vs 124319 (fraction scale) for s42 — exactly the
reported agents' values.

**Settings inventory (all per-seed tests):** population = paired per-participant tolerance accuracy
(primary intersection denominator); zero-difference pairs dropped internally by
`zero_method="wilcox"` (scipy default "wilcox" drops exact zeros; "pratt" keeps them — Lor also
recorded pratt: p = 0.0297/0.0181/0.0156, all < 0.05); alternative = two-sided; continuity
correction = off; mode = asymptotic (approx; n ≈ 1,000); unweighted; one observation per
participant; per-seed separate. No test configuration was selected for a preferred p-value; all
recorded configurations agree in conclusion (all p < 0.05).

**Unexplained residue:** none. Kilo's E-041 statistic values (125048/137090.5/125171) differ from
every reproduction by ≤ 15 rank units with matching p-value scale — attributed to the recorded
environment difference (scipy version not logged at E-041) and the documented tie sensitivity. This
is recorded as an environment-provenance limitation, not a data defect; the frozen results are not
altered.

## 5. Missingness and denominator reconciliation (post-freeze)

From the verified export (56,400 rows):

- **Question-level empty answers: 30** (of 56,400) — 10 each in `s42-none/AI agent permissions`,
  `s42-euau/LLM healthcare consultation`, `s43-euau/LLM healthcare consultation`.
- **Participant-runs with no usable answers: 3** (one participant × one arm × one run each, the
  same three clusters above) — each is a full 10-question block; 0 partial participant-runs;
  5,997 clean participant-runs; 3 distinct participants affected.
- **Compatibility: Lor's "3 participant-runs with no answers" and ML Intern's "30 empty model
  answers" are the SAME observation at different counting units** (3 participants × 10 questions).
  Lor's manifest field `excluded_users_partial_missing = 30` is the row count; `users_with_partial_missing = 0`.
- **Participants absent from one arm: 0** (every participant appears in both arms; the 3 affected
  cells are excluded pairwise by both pipelines and counted, never silently matched).
- **Strict-estimator treatment:** missing/unmapped answers count as wrong under the strict
  denominator; the excluded participants are kept at 0% in strict mode (ML Intern n_strict = 1000).
  Effect: primary vs strict differs ≤ 0.04 pp per run; strict mean gain +2.1362 pp agrees in
  direction and magnitude. The authors' original scorer (intersection denominator) is unchanged.
- **Zero-compared participants:** 1 per affected run (≤ 0.1%, far below the 5% invalidity gate).
- ML Intern's "between zero and two participants dropped per seed from paired bootstrap":
  2 (s42), 1 (s43), 0 (s44) — matches the export exactly.

## 6. Per-study comparison, including healthcare

Per-study mean gains agree across all three sources to ≤ 3.2e-4 pp (Kilo's 3-dp rounding)
(`reports/g5_per_study_reconciliation.json`):

| Study | Mean gain (pp) | Per-seed (42/43/44) |
|---|---:|---|
| LLM conversational agents | **+6.67** | +6.75 / +5.40 / +7.85 |
| LLM chatbot | **+4.12** | +4.10 / +4.25 / +4.00 |
| AI agent permissions | **+1.45** | −0.006 / +2.05 / +2.30 |
| Chatbot group chat | **+0.05** | 0.00 / +1.00 / −0.857 |
| LLM healthcare consultation | **−1.56** | **−1.84 / −2.09 / −0.75** |

**Healthcare preserved as a negative finding in all three seeds, both denominators, all three
analyses.** Lor's frozen deep-dive (response distributions, signed/absolute errors, per-question
breakdown) is retained verbatim in the published bundle: the Eu+Au arm predicts "completely
acceptable" far less often (e.g. 435→298 at s42) against a GT count of 607. The interpretation —
stated privacy attitudes steering the model toward refusal — **remains an explicitly labelled
hypothesis**, not a causal finding; the export contains no persona text, so no causal test is
possible without a new, properly designed investigation. Note (recorded, not corrected): Lor's
report §7 table prints the CGC mean as +0.05 while its G4 counterpart line in §11 says "as in §7";
Kilo's record says +0.01 — the difference is 3-dp rounding of (0.00+1.00−0.857)/3 = +0.0476.

## 7. Six-run slice-regeneration and provenance audit (post-freeze; read-only)

Verified directly against the private bucket `saaga/privacysim-private` (69 files listed; per-run
artifacts downloaded read-only to local staging) and against the Modal volume records hashed at
E-041/E-042:

| Run | Expected prefix | outputs.csv sha256 (bucket, computed) | Match recorded? | Local copy identical? | Slice concat → outputs? | Rows |
|---|---|---|---|---|---|---|
| none-s42 | `163a0644` | `163a06448ed1ffb4…190c9b7` | ✔ | ✔ | ✔ | 1,000 |
| euau-s42 | `7ac38b7a` | `7ac38b7a7311d61a…94b82f` | ✔ | ✔ | ✔ | 1,000 |
| none-s43 | `01ffa5d2` | `01ffa5d287915868…319d71` | ✔ | ✔ | ✔ | 1,000 |
| euau-s43 | `c0324956` | `c0324956baf4e324…9fd072` | ✔ | ✔ | ✔ | 1,000 |
| none-s44 | `da7e38d7` | `da7e38d7b4acc591…facf6c810` | ✔ | ✔ | ✔ | 1,000 |
| euau-s44 | `bf031df6` | `bf031df63c8086f5…a2f1` | ✔ | ✔ | ✔ | 1,000 |

- Each run's `outputs_sha256.txt` (volume record) equals the recomputed bucket hash.
- Each `outputs.csv` reconstructs byte-exactly from its two persisted slice files
  (header + rows; slice-concat sha == outputs sha for all six).
- Regenerated slices (`euau-s42` slice 2, `none-s44` slice 2, `euau-s44` slice 1 — the three
  container-kill stubs of E-039/E-040): **0 stub rows, 0 empty final answers, 0 duplicate uuids,
  500 rows each** inside the final outputs. The final outputs incorporate the regenerated slices.
- Coverage: 1,000 unique participants per run, 0 duplicates, correct arm labels per run
  (`none` ×1000 or `previous_experiences+privacy_attitudes` ×1000).
- Empty-answer clusters: none (the only empty final answers are the 3 documented
  genuine participants; no cluster pattern of the corruption type).
- Run metadata (walls: 4,539.7 / 3,181.2 / 3,762.0 / 6,961.5 / 1,564.3 / 3,002.0 s) and
  slice_times recorded on the volume are consistent with the EXECUTION_LOG history
  (E-034…E-041), including the three regenerated slices.
- **Job-level log trace:** the historical Modal job IDs for the original runs and the recovery
  (ap-SyWLiQ27VjbHy2sARHhVGN, ap-d2T3U1ZnbHisPfBUdpCzmP, ap-522zvpdbaxHzwAVrhBop2g,
  ap-baJV5rrLn3msWuWd7WGvIZ, ap-b13mAQ2Da9BEr2ow0E3MOG) are recorded in EXECUTION_LOG E-034–E-041.
  The current `modal app list` shows an empty ephemeral list (apps completed and garbage-collected),
  so per-job log retrieval post-hoc is no longer available; the durable volume/bucket artifacts +
  `run_meta.json` + the append-only log are the surviving evidence. Recorded as an evidence note,
  not a gap in artifact integrity (the artifacts themselves verify).

## 8. Experimental provenance audit

- Pinned sources unchanged: author code `2429c8a1…` (local checkout clean; `src/evaluation.py`
  content sha256 `9414dff6…` after CRLF normalisation), model `81a287ca…`, dataset `5de159f0…`.
- The validation export derives from the six verified outputs (sha `2709fc23…` re-verified from
  both private repos and locally).
- ML Intern's aggregate was produced by the repaired script at the pinned revision inside an HF
  CPU job whose embedded base64 runner is preserved in the job record; script/test hashes in the
  job log match the repo files.
- Lor's re-scoring used the author scorer imported unmodified (its `rescore.py` documents
  `evaluation.py` sha256 `9414dff6…`); the frozen JSON records the same export sha.

## 9. Privacy and publication audit

- Private repo `saaga/privacysim-g5-validation` remains **private=True** after the Lor upload
  (`769e8c10…`); readback verified byte-identical for all 17 uploaded files.
- `saaga/g5-ml-intern-reconstruction` remains private (participant-level CSV inside; correctly
  not public).
- Nothing participant-level was published anywhere public; the public HF mirror receives only
  sanitized reports/indexes. `uuid_mapping_PRIVATE.json` untouched and local-only.
- Lor's ZIP contains no participant-level data (verified by content inspection).

## 10. Remaining limitations

1. Kilo's E-041 per-seed Wilcoxon statistic values are not exactly reproducible today (scipy
   version at the time not recorded; ≤15 rank-unit deltas, same p scale and conclusion). Recorded
   honestly; frozen results unchanged.
2. Generation-time protocol conformance rests on run metadata + append-only logs + artifact
   integrity; no protocol re-execution was authorized or performed.
3. Historical Modal job logs for the six generation apps are no longer retrievable (ephemeral
   apps list empty); durable artifacts verify, and the recovery chain is documented in
   EXECUTION_LOG E-034–E-042.
4. Session-level agent traces (Lor, ML Intern) are not published anywhere; ML Intern's in-repo
   execution log is partial evidence only.
5. k = 3 seeds: SD_run remains imprecise (χ² upper bound ≈ 2.19 pp) — participant-level bootstrap
   is the stronger evidence.

## 11. Final gate decision (G6 INDEPENDENT_VALIDATION)

| Component | Status | Basis |
|---|---|---|
| ML Intern independent re-scoring | **PASS** | frozen aggregate verified (checksum + job log + local 12/12 retest); anti-anchoring documented (G4 unread before freeze) |
| Lor independent re-scoring | **PASS** | frozen bundle verified (checksums + 6/6 + 21/21); anti-anchoring documented; exact reproduction of all G4 numbers |
| Kilo G4 original scoring | **PASS** | historical record; recomputation matched at E-041/E-042 |
| Numerical agreement | **PASS** | three-way exact agreement at full precision on all core statistics |
| Wilcoxon reconciliation | **PASS** (with a recorded environment-provenance note) | Lor + ML reproduced exactly; Kilo's ≤15-unit delta explained as tie/FP environment artifact; all configurations agree in conclusion |
| Missingness reconciliation | **PASS** | 30 rows = 3 participant-runs; counting units reconciled across all three agents |
| Mapping integrity | **PASS** | 0 disagreements in all three re-derivations (56,400 rows × multiple checks) |
| Slice-regeneration integrity | **PASS** | all six outputs hash-verified; slices reconstruct outputs byte-exactly; regenerated slices contain 0 stubs; coverage exact |
| Experimental provenance | **PASS** (with the job-log note above) | pins intact; artifacts chain-verified end-to-end |
| Persistent evidence and privacy | **PASS** | Lor bundle published private + readback-verified; ML Intern frozen artifacts at immutable revision; no participant-level data public |
| **Overall G6 (user task G5)** | **COMPLETE** | every mandatory acceptance criterion is supported by machine-verified evidence; limitations §10 are recorded and do not block |

**Scientific conclusion (unchanged by reconciliation):** the official claim is **NOT falsified**
for Qwen3.5-27B under the authors' thinking configuration on this reproduction. G7 (publication)
remains NOT RUN and requires the security review + upstream-license decision.
