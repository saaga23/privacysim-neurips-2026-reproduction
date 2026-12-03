# G5 — Role assignments and access paths

## Artifacts

| Artifact | Location | Access |
|----------|----------|--------|
| Validation export (pseudonymous, per-question) | private HF dataset `saaga/privacysim-g5-validation` (created, private, empty) — upload pending user approval | read: reviewers; write: Kilo only |
| Pinned author scorer | `james-flemings/PrivacySIM` @ `2429c8a1…` (public GitHub) | public |
| Kilo's G4 statistics (for comparison only) | `reports/g4_statistics.json` + `reports/g4_report.md` (public GitHub) | public |
| Raw run outputs (participant data, model reasoning) | Modal volume `/logs/runs/<run_id>/` + private bucket `saaga/privacysim-private` | Kilo only; NOT exposed to reviewers |
| UUID→pseudonym mapping | local private file + private bucket (Kilo only) | Kilo only |
| Trackio aggregates | Space `Neurips-2026-MLIntern-Repro/privacysim-trackio` | public read |

## Lor — independent re-score + scientific assessment

**Responsibilities:** re-score the six runs from the validation export using
the pinned author scorer semantics; check the original scorer and evaluation
semantics (parse/mapping/denominator behaviour); compare against v1 and v2;
produce an independent scientific assessment with its own verdict.

**Access path:** Lor runs via the Lor web interface (browser) — established
2026-12-01 (local install aborted; see `docs/DECISION_LOG.md` D-011). Lor
**can read public GitHub and public HF artifacts** (the plan, the methodology,
the pinned scorer, Kilo's reports, Trackio aggregates).

**Limitation (verified):** Lor has **no Hugging Face credentials in this
environment and no linked account we can verify** — access to the PRIVATE
validation repo cannot be confirmed from here. Options: (a) the user links
their HF account inside Lor's web session so Lor can read the private repo
with the user's own read token; (b) the user explicitly approves making the
export repo readable to Lor via a scoped token the user creates in their
dashboard (Kilo must not create or share credentials); (c) Kilo publishes a
sanitised aggregate-only extract publicly (no participant-level rows) — the
per-question export would then NOT be available to Lor and Lor's re-score
would work from aggregates + the pinned scorer's public code. **The choice
belongs to the user.** No credentials are sent to any agent.

## ML Intern — independent statistical reconstruction

**Responsibilities:** independently reconstruct the statistics (per-arm means,
SDs, per-seed gains, mean gain, SD_run, bootstrap CIs, Wilcoxon) from the
validation export; compare v1/v2 references; identify discrepancies vs Kilo's
reported numbers.

**Access path:** ML Intern operates through the Hub with the user's
authenticated session (the hackathon's ML Intern tooling). It **can read
public repos and the Trackio space** immediately. Private-repo read access
follows the user's token scope — once the export is uploaded to
`saaga/privacysim-g5-validation` (private), ML Intern's access depends on the
user's session having read access to that repo (it will — same user namespace,
unless the user restricts tokens). **Not verified end-to-end until the export
is uploaded and ML Intern actually reads it**; documented as the pending
verification step after user approval.

## Kilo — coordination and integrity

**Responsibilities:** verify run integrity and the regenerated slices
(done in G4, re-verified for G5: sha256 of all six outputs match the recorded
values); verify Trackio aggregate persistence (done: 6/6 G4 runs + smoke +
schema runs, verified via the space read-API); verify private artifact access
and provenance; coordinate evidence; reconcile reviewer findings into
`reports/G5_RECONCILIATION.md`.

## Privacy gate (summary — full classification in the export manifest)

| Field | Classification |
|-------|----------------|
| case_id, participant_pseudonym, study, question_id, arm, seed, run_id | **necessary** |
| gt_value, gt_raw_label | **necessary** (already-public benchmark ground truth) |
| model_value, model_answer_token | **necessary** (model output needed for the original mapping logic) |
| parse_ok, model_mapped, gt_mapped | **necessary** |
| original UUIDs, persona fields, raw human response dicts, full prompts, model reasoning | **excluded / sensitive** — never in the export |
| uuid→pseudonym mapping | **kept private** (Kilo only), never uploaded |

**Do not upload the export or expose it to reviewers until the user approves**
the dataset contents (see `G5_PLAN.md` step 1).
