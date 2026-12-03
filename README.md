# PrivacySIM — NeurIPS 2026 Reproduction (Hugging Face ML Intern Repro Hackathon)

Reproduction of one central claim from **PrivacySIM: Evaluating LLM Simulation
of User Privacy Behavior** (arXiv:[2605.12147v2](https://arxiv.org/abs/2605.12147v2))
for the [NeurIPS 2026 × Hugging Face ML Intern Repro hackathon](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/README).

## Target claim

One row of **Table 3, page 8** (also Figure 2 p.6, Table 4 p.9): for
**Qwen3.5-27B**, conditioning on previous experiences + privacy attitudes
(`Eu+Au`) raises tolerance accuracy over the no-persona prompt —
`acc(none)` = 34.54 → `acc(Eu+Au)` = 37.03.

This repository reproduces **only that row**. It makes no claim about the other
seven models in Table 3. Falsification criterion (from the official claim list):
the `Eu+Au` gain over `none` is not positive, or is within run-to-run variation
(~3 points), for the tested model.

## Pinned sources

| Source | Pin |
|--------|-----|
| Paper | arXiv:2605.12147 **v2** (last revised 11 Nov 2026) |
| Author code | [james-flemings/PrivacySIM](https://github.com/james-flemings/PrivacySIM) @ `2429c8a1b98d392cb0539ab0dbb49621112c2c74` ("Adding entire preferences", 2026-05-07) |
| Author dataset | [`jamesflemings/PrivacySIM`](https://huggingface.co/datasets/jamesflemings/PrivacySIM) @ `5de159f00bfac2ca2e7f4a50698ead7baf16d6bd`, config `sampled` (1,000 participants) |
| Claim list | Row 413 of `Neurips-2026-MLIntern-Repro/papers` — see [docs/claim-list-check.md](docs/claim-list-check.md) |
| Existing reproduction artifacts | [`saaga/privacysim-repro`](https://huggingface.co/datasets/saaga/privacysim-repro) (governance, run registry, gate ledger) |

## Current status

**No experiment has been completed. No accuracy number exists.** The protocol is
corrected and gated; all scripts below are **untested** (never executed). Do not
treat any number in this README as a result.

- ✔ Manifest audit script written (untested), smoke-test harness written (untested)
- ✔ Compute-access paths documented (Hugging Face Jobs user-namespace verified; Modal path written, untested)
- ✖ Manifest audit not yet run
- ✖ Smoke test not yet run
- ✖ Full run not started

## Execution gates

Every stage must pass before the next; evidence is recorded in the gate ledger
on the Hugging Face dataset repo.

`Manifest Audit → Smoke Test → Cost Approval → Full Experiment → Independent Validation → Publication`

1. **Manifest audit** — `scripts/audit_manifest.py` (CPU, ~1 min): hard
   assertions that the 1,000-participant paired manifest (200 per study, both
   prompt arms, identical ground truth) is exact.
2. **Smoke test** — `scripts/smoke50.py` (1× A100-80GB): 50 prompts
   (5 studies × 5 participants × 2 arms); measures throughput, truncation and
   JSON validity, and projects full-run cost from measured numbers.
3. **Cost approval** — cost table computed from measured smoke throughput,
   against a hard spending ceiling, before any full run.
4. **Full experiment** — 2,000 prompts (1,000 participants × 2 arms) via the
   authors' `src/user_simulation.py`, unmodified.
5. **Independent validation** — a separate agent re-scores raw outputs and
   reports its own verdict.
6. **Publication** — public Space + submission; requires scientific and
   security review.

## Where results will live

GitHub holds source code and documentation only. Per hackathon rules,
experiments live on the Hub:

| Artifact | Location |
|----------|----------|
| Experiment dataset, logs, agent trace | [`saaga/privacysim-repro`](https://huggingface.co/datasets/saaga/privacysim-repro) |
| Large intermediate artifacts | `hf://buckets/saaga/privacysim-artifacts` |
| Metrics (Trackio) | [`Neurips-2026-MLIntern-Repro/privacysim-trackio`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/privacysim-trackio) |
| Final public submission Space | created only at the publication gate |

## Repository layout

```
scripts/  reproduction scripts (see below)
docs/     methodology, audit items, claim-list verification
reports/  audit and validation reports (added as gates pass)
```

| Script | Purpose | Status |
|--------|---------|--------|
| `scripts/audit_manifest.py` | Gate 1 manifest audit (CPU) | **untested** |
| `scripts/smoke50.py` | Gate 2 stratified 50-prompt smoke | **untested** |
| `scripts/analyze.py` | Scoring + inference audit (missing/unmapped/parse separation, strict variant, stratified bootstrap) | **untested** |
| `scripts/privacysim_run.sh` | Stage driver: `env → data → audit → smoke → full → eval` | **untested** |
| `scripts/modal_app.py` | Modal execution path (fallback if HF Jobs unavailable) | **untested** |

All scripts preserve the authors' implementation: prompts, the scorer
(`src/evaluation.py::evaluate_single_row`, `TOLERANCE_FRACTION`) and the vLLM
construction are used unmodified. Declared deviations from the authors' config
(budget-driven) and the statistical analysis plan are documented in
[docs/methodology.md](docs/methodology.md). Known audit items are in
[docs/audit-items.md](docs/audit-items.md).

## License

Multi-license collection (decided 2026-12-03, G7):

- **Original project code** — [MIT](LICENSE) (`scripts/LICENSE`).
- **Original research documentation and reports** — [CC BY 4.0](reports/LICENSE_DOCS.md).
- **Upstream materials** — their own licenses, preserved and attributed in
  [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md): author code MIT,
  author dataset CC BY 4.0 with per-study source licenses (MIT / CC BY / CC0 /
  MIT / CC BY), model Apache 2.0, paper cite-only. No blanket license is
  applied to third-party materials.
