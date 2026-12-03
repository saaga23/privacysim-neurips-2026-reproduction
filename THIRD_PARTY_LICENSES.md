# THIRD_PARTY_LICENSES — PrivacySIM reproduction

Recorded 2026-12-03 (G7). Every upstream layer keeps its own license; nothing
here is relicensed by this project. Our original code is MIT (`scripts/LICENSE`);
our original documentation/reports are CC BY 4.0 (`reports/LICENSE_DOCS.md`).

## 1. Paper

| | |
|---|---|
| Work | "PrivacySIM: Evaluating LLM Simulation of User Privacy Behavior" (Flemings & Annavaram) |
| Revision used | arXiv:2605.12147**v2** (last revised 2026-11-11) |
| License | arXiv default distribution terms (abstract page references a CC BY route; the paper itself is **cite-only** in this project) |
| What we use | claim values (Table 3 row), research framing — **cited, not copied** (no PDF, figures, or substantial text redistributed) |
| URL | https://arxiv.org/abs/2605.12147v2 |

## 2. Author code

| | |
|---|---|
| Work | `james-flemings/PrivacySIM` |
| Revision used | `2429c8a1b98d392cb0539ab0dbb49621112c2c74` |
| License | **MIT** (LICENSE file at the pinned commit; verified 2026-12-03 via GitHub API) |
| What we use | the scorer (`src/evaluation.py`) executed **unmodified**; engine/sampling semantics referenced by our driver; the pinned checkout is fetched at run time, not redistributed |
| Attribution | MIT notice + repo link (below) |
| URL | https://github.com/james-flemings/PrivacySIM/blob/2429c8a1b98d392cb0539ab0dbb49621112c2c74/LICENSE |

MIT license text (upstream): standard MIT — copyright (c) per upstream LICENSE
file; preserved verbatim in the upstream repository.

## 3. Author dataset

| | |
|---|---|
| Work | `jamesflemings/PrivacySIM` (config `sampled`, 1,000 participants) |
| Revision used | `5de159f00bfac2ca2e7f4a50698ead7baf16d6bd` |
| License | **CC BY 4.0** (dataset card) **with per-row source-study licenses** (upstream `THIRD_PARTY_LICENSES.md` at the pin, fetched 2026-12-03) |
| What we use | participant personas + ground truth to generate cached outputs; **no participant data is redistributed by this project** (aggregates only) |
| URL | https://huggingface.co/datasets/jamesflemings/PrivacySIM |

### Per-study source licenses (from the upstream THIRD_PARTY_LICENSES.md)

| Study (domain) | Upstream license | Redistribution |
|---|---|---|
| LLM healthcare consultation | MIT | permitted (keep notice) |
| AI agent permissions | CC BY 4.0 | permitted (attribution) |
| LLM chatbot | CC0 1.0 | permitted (public domain) |
| Chatbot group chat | MIT | permitted (keep notice) |
| LLM conversational agents | CC BY 4.0 | permitted (attribution) |

## 4. Model

| | |
|---|---|
| Work | `Qwen/Qwen3.5-27B` |
| Revision used | `81a287ca484a5e71148f5beb7f367bb5286d70f9` |
| License | **Apache 2.0** (model card `license_link`; card checked 2026-12-03) |
| What we use | generated the cached outputs we score; no weights redistributed |
| URL | https://huggingface.co/Qwen/Qwen3.5-27B/blob/main/LICENSE |

## 5. Validation agents' artifacts

| Artifact | Terms | Where |
|---|---|---|
| ML Intern reconstruction (`g5_reconstruction.py`, tests, aggregate, reports) | published at its own pinned revision; **attribution by link** (no relicensing by us) | `saaga/g5-ml-intern-reconstruction` @ `c4d39fb3…` |
| Lor validation bundle (frozen results, report) | aggregate-only, published by link (private repo); **attribution by link** | `saaga/privacysim-g5-validation` @ `769e8c10…` |

## 6. Libraries (runtime; each under its own license, unmodified)

torch 2.10.0+cu128 (BSD-style + cu128 terms) · vllm 0.19.0 (Apache 2.0) ·
transformers 5.6.2 (Apache 2.0) · flashinfer 0.6.6 (Apache 2.0/MIT) ·
datasets 5.0.1 (Apache 2.0) · numpy 2.2.6 (BSD-3) · pandas 2.3.3 (BSD-3) ·
scipy 1.18.1 (BSD-3) · gradio 6.33.0 (Apache 2.0) · huggingface_hub (Apache 2.0).

## 7. Combined-project statement

The combined project is a **multi-license collection**: MIT (our code) +
CC BY 4.0 (our docs/reports) + the upstream licenses above (unmodified and
attributed). No single blanket license is applied to third-party materials.
