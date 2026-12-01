# Methodology

Pinned to arXiv:2605.12147**v2** and author code
`james-flemings/PrivacySIM@2429c8a1b98d392cb0539ab0dbb49621112c2c74`. No earlier
paper revision is quoted anywhere.

## Scope

One row of Table 3: **Qwen3.5-27B**, `acc(none)` = 34.54 → `acc(Eu+Au)` = 37.03.
Not the other seven models, and not the "best model ≤ ~40.4% / >45%" statements
(those depend on Gemini 3.1 Pro).

## Method (preserved exactly from the authors)

- Prompt arms: `none` (persona fields suppressed) and
  `previous_experiences+privacy_attitudes` (Eu+Au); 1,000 participants × 2 arms
  = 2,000 prompts.
- Tolerance accuracy at τ = 0.15 × domain scale width: exact match on the four
  Likert scales (0.15 × width < 1 ⇒ integer steps require err == 0); **±15
  points** on the 0–100 chatbot scale (`DOMAIN_SCORE_RANGE["llm chatbot"] =
  100.0` in the authors' scorer — see audit items).
- Sampling: temperature 1.0, top_p 0.95, top_k 20, seed 42.
- Scoring: the authors' `src/evaluation.py` unmodified.

## Declared deviations (budget-driven)

| Setting | Authors | This run | Why |
|---------|---------|----------|-----|
| `tensor_parallel_size` | 8 (8× A100-40GB) | 1 (1× A100-80GB) | budget |
| `max_tokens` | 32768 | 1024 | budget; answers are short JSON |
| thinking | `enable_thinking=true`, `reasoning_effort` from their per-model config | **disabled** | budget; largest deviation |

Cost of the thinking deviation: the model is not run as the paper ran it, so
absolute numbers may shift even if the direction replicates. One sample per
prompt means run-to-run variation is not measured by a single run.

## Statistical analysis (pre-registered)

- Primary: tolerance accuracy under the authors' denominator, with missing /
  unmapped / parse-error counts reported **separately** (the authors'
  `compared_questions` silently drops missing and unmapped keys).
- Strict sensitivity: every missing/unmapped answer scored as incorrect; the
  primary–strict difference measures the bias the authors' denominator
  introduces.
- Interval: paired, study-stratified participant bootstrap, 5,000 resamples,
  participants resampled within study, study sizes fixed.

## Verdict criteria

- **Verified** — Eu+Au gain positive and direction holds under the strict variant.
- **Falsified** — gain not positive, or within run-to-run variation (~3 points).
- **Inconclusive** — run cannot decide (truncation, parse errors).

Single-model scope is stated in every verdict.

## Workflow

1. `scripts/privacysim_run.sh env` — pinned author repo checkout + pinned
   dependency set (vllm==0.19.0, torch==2.10.0, transformers==5.6.2).
2. `scripts/privacysim_run.sh data` — 1,000 participants → 2,000 two-arm prompts.
3. `scripts/privacysim_run.sh audit` — **gate**: must exit 0.
4. `scripts/privacysim_run.sh smoke` — **gate**: read the projection before `full`.
5. `scripts/privacysim_run.sh full` — 2,000 prompts (after cost approval).
6. `scripts/privacysim_run.sh eval` — authors' `src/evaluation.py` + `scripts/analyze.py`.

Modal equivalent: `scripts/modal_app.py` stages `audit → smoke → full → evaluate`
on the participant's own Modal allocation, same pinned code and scorer.
