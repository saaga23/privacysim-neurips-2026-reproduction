# Claim-list eligibility check

Hackathon rules require selected papers to come from the official claim list.
Public availability on arXiv alone is not sufficient.

| Field | Value |
|-------|-------|
| Paper | PrivacySIM: Evaluating LLM Simulation of User Privacy Behavior |
| arXiv ID | `2605.12147` |
| Official claim list | `Neurips-2026-MLIntern-Repro/papers` dataset (backing the claim-list Space) |
| Row | **413** |
| Track | `evaluations_datasets` |
| Difficulty | `harder` |
| Claim source | Table 3, page 8 (also Figure 2, page 6 and Table 4, page 9) |
| Comparison | Same model, `acc(none)` vs `acc(Eu+Au)` across GPT-5.4 Mini/low/medium, Gemini 3 Flash/Pro, Qwen3.5 27B/122B |
| Falsification criterion | Eu+Au gain not positive, or within run-to-run variation (~3 points), for the tested model; or best model clearly exceeds ~45% |

**Verified 2026-12-01** against `datasets.load_dataset("Neurips-2026-MLIntern-Repro/papers")`:
1,046 rows; exactly one row has `arxiv_id == "2605.12147"` (row 413, title
matches). PrivacySIM is eligible.
