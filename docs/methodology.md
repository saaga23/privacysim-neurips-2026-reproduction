# Methodology

Pinned to arXiv:2605.12147**v2** and author code
`james-flemings/PrivacySIM@2429c8a1b98d392cb0539ab0dbb49621112c2c74`. No earlier
paper revision is quoted anywhere. G2 manifest audit evidence is frozen; this
document implements the Lor review corrections approved for G3.

## Pinned sources (incl. model)

| Source | Pin |
|--------|-----|
| Paper | arXiv:2605.12147 **v2** (last revised 11 Nov 2026) |
| Author code | `james-flemings/PrivacySIM` @ `2429c8a1b98d392cb0539ab0dbb49621112c2c74` |
| Author dataset | `jamesflemings/PrivacySIM` @ `5de159f00bfac2ca2e7f4a50698ead7baf16d6bd`, config `sampled` |
| Model | `Qwen/Qwen3.5-27B` @ `81a287ca484a5e71148f5beb7f367bb5286d70f9` (resolved 2026-12-02) |

## Scope

One row of Table 3: **Qwen3.5-27B**. Not the other seven models, and not the
"best model ≤ ~40.4% / >45%" statements (those depend on Gemini 3.1 Pro).

## Primary inference configuration (P0-1, restored 2026-12-02)

The authors' configuration (`configs/models.yaml` qwen3.5_27B + vllm defaults),
used exactly for both arms in every run: thinking **enabled**,
`reasoning_effort=medium`, `max_tokens=max_model_len=32768`, temperature 1.0,
top_p 0.95, top_k 20, presence_penalty 0.0, frequency_penalty 0.0, KV cache
fp8, reasoning parser qwen3, batch 256, max_num_seqs 256, gpu_memory_utilization
0.88, and the authors' Qwen3.5 engine kwargs (chunked prefill 2048, prefix
caching, mamba_cache_mode=align, mamba_block_size=8, language_model_only,
attention_backend=flashinfer, performance_mode=interactivity). Seeds 42
(primary), 43, 44 (repeats).

**Declared deviation:** `tensor_parallel_size=1` on 1× A100-80GB (authors: 8 on
8× A100-40GB). Outputs are not bit-identical — which is why run-to-run variance
is measured (P0-4). Environment: Python 3.10.x with the authors'
`requirements.lock` (vLLM 0.19.0, torch 2.10.0+cu128, transformers 5.6.2,
flashinfer 0.6.6) plus `datasets` (lock omits it). The model card's
`presence_penalty=1.5` recommendation is noted but **not** followed: the
authors' code of record uses 0.0 (review M-3) — follow the code that produced
Table 3.

If any required option is unsupported by the pinned vLLM/model combination, the
run stops and documents the incompatibility — no silent replacement.

## Method (preserved exactly from the authors)

- Prompt arms: `none` (persona fields suppressed) and
  `previous_experiences+privacy_attitudes` (Eu+Au); 1,000 participants × 2 arms
  = 2,000 prompts per run.
- Tolerance accuracy at τ = 0.15 × domain scale width: exact match on the four
  Likert scales; **±15 points** on the 0–100 chatbot scale
  (`DOMAIN_SCORE_RANGE["llm chatbot"] = 100.0`; the option count 101 is not
  used — see `docs/audit-items.md` §1).
- Sampling: temperature 1.0, top_p 0.95, top_k 20, per-run seed.
- Scoring: the authors' `src/evaluation.py` unmodified.
- The authors' known prompt-engineering bugs (LCA scale label A7; healthcare
  questionnaire stray `\n"` A8) are preserved for fidelity and reported.

## Statistical analysis (pre-registered, review §6)

- **Primary estimator:** the authors' `ALL_DOMAINS` value from the unmodified
  `evaluation.py`; per-study equal weight via 200 users per study. User drops
  per arm/study reported.
- **Secondary:** equal-weighted, paired, study-stratified participant bootstrap
  (5,000 resamples) + paired Wilcoxon signed-rank (per user).
- **Strict sensitivity:** denominator = questions with **mappable ground
  truth**; `model_missing`, `model_unmapped`, `gt_missing` counted separately;
  users with 0 compared questions score 0% in strict mode.
- **Unmapped gate:** |unmapped_Eu+Au − unmapped_none| > 1 pp ⇒ primary and
  strict both in the headline.
- **Run-to-run component:** k ≥ 3 seeds ⇒ per-arm mean ± SD across runs and
  gain ± SD across runs; optional two-level bootstrap (runs, then users).

## Verdict rules (pre-registered 2026-12-02, before any run)

Both published references are preserved (review P0-3):

| Reference | acc(none) | acc(Eu+Au) | gain | Used for |
|-----------|-----------|------------|------|----------|
| **v1 official hackathon claim row** | 34.53% | 36.41% | **+1.88 pp** | official falsification criterion |
| **v2 current paper** | 34.54% | 37.03% | **+2.49 pp** | numerical agreement |

The v1→v2 change (Eu+Au +0.62 pp on the Qwen row only, unexplained) is recorded
as an author-side revision, not an experimental finding.

**1. Official falsification** — across k ≥ 3 independent seeds under the
authors' configuration, the official claim is **falsified** for the tested
model iff: mean persona gain ≤ 0, or mean gain ≤ 2 × SD_run(gain) (measured
between-seed SD of the gain). The claim list's "~3 points" is illustrative,
never substituted for the measured SD.

**2. Statistical non-robustness** (weakens, does not falsify): bootstrap 95% CI
of the gain includes 0 in most runs; the gain disappears under the strict
denominator; sign flips in ≥ 3 of 5 studies; paired Wilcoxon p > 0.05.

**3. Invalid experiments** (no scientific verdict): audit failure; unpinned
model/engine; > 5% of users with 0 compared questions in either arm; unmapped
difference > 1 pp without strict-variant agreement; lost or partial outputs.

**4. Inconclusive comparisons:** thinking off or reduced token cap; different
decoding, model revision or quantisation; a different prompt template
(including "fixing" the authors' A7/A8 bugs); a different scorer — reported as
"consistent/inconsistent under a modified setup", **never a falsification**.

A failed or incomplete experiment is never a scientific falsification.

## Workflow

1. `scripts/privacysim_run.sh env` — pinned author repo checkout + pinned
   dependency set (vllm==0.19.0, torch==2.10.0+cu128, transformers==5.6.2,
   flashinfer==0.6.6).
2. `scripts/privacysim_run.sh data` — 1,000 participants → 2,000 two-arm prompts.
3. `scripts/privacysim_run.sh audit` — **gate G2: PASSED** (2026-12-01, E-022;
   evidence frozen).
4. `scripts/privacysim_run.sh smoke` — **gate G3** (bounded operational test;
   no accuracy).
5. `scripts/privacysim_run.sh full` — 2,000 prompts per seeded run (G4 approval).
6. `scripts/privacysim_run.sh eval` — authors' `src/evaluation.py` +
   `scripts/analyze.py`.

Modal equivalent: `scripts/modal_app.py` stages `prep → smoke → full →
evaluate` on the participant's Modal allocation, same pinned code, model,
dataset and scorer; outputs persist on the volume under `/logs/runs/<run_id>/`.
