# G7 — Award-eligibility assessment (2026-12-04, from the live org page v20)

Source: https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro (README v20,
fetched 2026-12-04; changelog + body verified).

## Official rules that changed our earlier planning

| Rule | Text (verified) | Implication for us |
|---|---|---|
| Build-entry required | "No build entry, no award. A reproduction on its own cannot win any award, including Best Reproduction on Modal and Community choice. The submission form only accepts a submission with at least one build category." | We MUST enter ≥1 of the five build categories (RL env / workflow app / explainer / falsification / open artifact). |
| Deadline | "Dec 13, 23:59 Anywhere on Earth"; "You can edit and resubmit until the deadline"; "Changes after the deadline do not count." | Cutoff now published (AoE); submission form opens **Dec 5** (step 4). |
| Eligibility | Eligible submissions must be fully public on the Hub with PII scrubbed. | Public release + trace publication remain gated on owner approval. |
| Best Explainer | "public, interactive, single-page Space (Gradio or static HTML) that fits on about one screen and explains a concept from the paper that you found confusing, for a general technical audience... The README has a section written by you on why you chose this concept, what was confusing about it and how your Space explains it." | Our current Space is a 6-tab dashboard — does NOT fit "single-page, about one screen, one confusing concept". README-explainer section also must be **written by the owner**. |
| Best Workflow App | "Gradio workflow app that compares the paper with earlier work side by side, or connects it to another related model." | Not our current form. |
| Open Artifact | "Anything else useful and open that comes out of your reproduction, for example a model, a dataset or a tool." | Our sanitized reproduction toolchain (runner + config + reports + audit pipeline) qualifies as a "tool". |
| Best Reproduction on Modal | "additional category... clean, complete and easy to re-run... Any agent can drive it... code, logs, results and trace still go on the Hub." | Genuinely supported by our evidence (six runs on Modal A100-80GB, hashed outputs, run_meta, cost ledger) — but it is NOT a substitute for a build entry. |
| One Space per paper | "What to submit: One public Space per paper." | We must NOT create a second Space for this paper; any explainer rework must happen in the SAME Space. |

## Assessment of the current 6-tab dashboard

**Fails Best Explainer as-is.** Criteria require: single-page / about one
screen / explains ONE confusing concept / README section written by the
participant. Our dashboard is a comprehensive multi-tab evidence browser —
better suited as the "Space containing the reproduction" (code, env, results,
verdict, logs, trace links) than as an Explainer entry.

## Recommendation (choose ONE of two; do not add a second Space)

### Option 1 — REWORK the existing Space into a focused one-page explainer (recommended)
- Keep the current Space as the one public Space (satisfies "one Space per
  paper" and remains the Modal-reproduction artifact).
- Restructure the DEFAULT view: a single-screen interactive explainer of ONE
  confusing paper concept (candidates: the tolerance-accuracy rule ±15 on a
  0–100 scale; or "what the Eu+Au persona actually conditions on"; or "why
  five-study accuracy caps ~40%").
- Retain the detailed 6-tab evidence (method, validation, results, reproduce,
  limitations) as secondary tabs / linked documentation — the judged
  Explainer view is the landing screen.
- README gains a section **written by the owner** ("why I chose this concept,
  what was confusing, how the Space explains it") — Kilo cannot author this.
- Result: same Space, qualifies for Best Explainer + keeps Modal
  Reproduction + Open Artifact eligibility, one Space per paper satisfied.

### Option 2 — ENTER OPEN ARTIFACT instead
- Keep the dashboard Space as-is (it already contains the full toolchain:
  run_experiment.py, run_config.toml, audit pipeline, frozen reports, logs,
  trace links).
- Open Artifact = "a tool that comes out of your reproduction": our sanitized
  **reproduction toolchain** (the 8-stage runner + pinned config + audit +
  reconciliation JSONs) is a genuine, useful, open artifact.
- Lower rework cost; but Explainer is the strongest fit for our interactive
  dashboard content.

**Recommendation: Option 1** — rework the default view into a one-screen
explainer of the tolerance-accuracy concept (single most confusing, paper-core
idea), keep the evidence tabs, and have the owner write the README explainer
section. This is achievable in the existing Space and unlocks Explainer +
Modal + Open Artifact without violating the one-Space rule.

## Owner decisions required
1. Confirm Option 1 vs Option 2.
2. Choose the confusing concept to explain (tolerance rule / persona conditioning / study-cap).
3. Author the README explainer section (their voice, required by the rules).
4. Approve public visibility (needed for ANY award; form opens Dec 5, deadline Dec 13 23:59 AoE).
