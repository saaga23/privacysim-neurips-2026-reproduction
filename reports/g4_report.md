# G4 final statistical report — three-seed reproduction

**Date:** 2026-12-03 · **Executor:** Kilo · **Configuration:** the authors' thinking
configuration (P0-1), pinned model `81a287ca…`, dataset `5de159f0…`, author code
`2429c8a1…`; environment Python 3.10.17 / vLLM 0.19.0 / torch 2.10.0+cu128 /
transformers 5.6.2 / flashinfer 0.6.6; 1× A100-SXM4-80GB, TP=1 (declared deviation).

## Runs (all 1,000 participants × 1 arm, authors' scorer unmodified)

| Run ID | Seed | Arm | Primary acc | Strict acc |
|--------|------|-----|-------------|------------|
| `run-20261202-full-none-s42` | 42 | none | **35.4183%** | 35.3829% |
| `run-20261202-full-euau-s42` | 42 | Eu+Au | **37.2301%** | 37.1929% |
| `run-20261202-full-none-s43` | 43 | none | **34.8586%** | 34.8586% |
| `run-20261202-full-euau-s43` | 43 | Eu+Au | **36.9856%** | 36.9486% |
| `run-20261202-full-none-s44` | 44 | none | **34.8200%** | 34.8200% |
| `run-20261202-full-euau-s44` | 44 | Eu+Au | **37.3286%** | 37.3286% |

## Pre-registered statistics (k = 3 seeds)

| Quantity | Value |
|----------|-------|
| none mean ± SD_run | **35.0323% ± 0.3348** |
| Eu+Au mean ± SD_run | **37.1814% ± 0.1766** |
| Per-seed gains | +1.8118 / +2.1270 / +2.5086 pp |
| **Mean persona gain** | **+2.1491 pp** |
| **Between-seed SD of gain (SD_run)** | **0.3489 pp** |
| 2 × SD_run | 0.6979 pp |

**Falsification rule (pre-registered):** falsified iff mean gain ≤ 0 **or**
mean gain ≤ 2 × SD_run. **Mean gain (+2.1491) > 0 and > 0.6979 → the official
claim is NOT falsified for Qwen3.5-27B under this reproduction.**

## Reference comparisons

| Reference | none | Eu+Au | gain | Our mean gain vs reference |
|-----------|------|-------|------|---------------------------|
| **v1 official claim row** | 34.53% | 36.41% | +1.88 pp | +2.15 vs +1.88 (+0.27) |
| **v2 current paper** | 34.54% | 37.03% | +2.49 pp | +2.15 vs +2.49 (−0.34) |

Numerical agreement with v2: Eu+Au 37.18 vs 37.03 (**+0.15 pp**); none 35.03 vs
34.54 (+0.49). The reproduction **supports the positive-gain claim** for the
tested model: the gain is positive in all three seeds, every per-seed bootstrap
95% CI excludes zero (s42 [0.39, 3.28]; s43 [0.72, 3.54]; s44 [1.06, 4.04]),
and the paired Wilcoxon test is significant in all three seeds (p = 0.0172 /
0.0055 / 0.0056).

## Per-study gains (pp, mean across seeds)

| Study | Gain |
|-------|------|
| LLM conversational agents | +6.67 |
| LLM chatbot | +4.12 |
| AI agent permissions | +1.45 |
| Chatbot group chat | +0.01 |
| LLM healthcare consultation | **−1.57** |

Healthcare is negative in all three seeds (−1.84 / −2.09 / −0.75); the overall
gain survives (sign flips in 1 of 5 studies, below the non-robustness trigger
of ≥ 3 flips — recorded as a per-study observation, not a headline).

## Diagnostics (all six runs)

Missing answers ≤ 10 per run (≤ 1%), unmapped 0, empty answers 0, parse errors
≤ 1, zero-compared users ≤ 1 (≤ 0.1% — within the 5% validity rule). Strict
sensitivity agrees with the primary direction in every seed.

## Execution history (recovery transparency)

Three slices were corrupted by container kills mid-generation (stub rows with
empty thoughts+answers passing a naive row-count check) and were regenerated
with identical run IDs, seeds and configuration after the corruption was
diagnosed; the corrupt merged outputs were preserved in the private backup
bucket before deletion. Final data: all six runs 1,000/1,000 rows with
≤ 1 parse error each.

**Actual Modal expenditure:** cycle total **$31.74** of the $40 budget
(six primary runs ≈ $21.1; slice-recovery + interrupted attempts ≈ $9.2;
G3 smoke $1.07; prep/builds/misc ≈ $0.4); **$0 out-of-pocket** (spend limit
$0 active throughout).

Machine-readable numbers: `g4_statistics.json` (same directory).
