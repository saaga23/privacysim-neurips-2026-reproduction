# G7 publication checklist

Status at 2026-12-03. G5/G6 preserved PASS. This is the publication-readiness
record; nothing public has been switched on.

| # | Item | Status | Evidence / gap |
|---|------|--------|----------------|
| 1 | Canonical state verified | DONE | GitHub `6991c06`; HF mirror `6309c5d`; Lor `769e8c10`; ML Intern `c4d39fb3` + aggregate sha `897fde3f…b145` exact (re-verified this phase) |
| 2 | Hackathon requirements recorded | DONE | org page fetched 2026-12-03: one public Space per paper; code/env/results/logs/verdict/agent-trace; PII scrub mandatory; deadline Dec 13; submission form **TBD** |
| 3 | Security & privacy audit | DONE | working tree 39 files + 115 history blobs scanned (regex set: hf_/ghp_/sk_/modal tokens, bearer, emails, UUIDs, pseudonyms, private paths); findings = column-name references only; 0 secrets, 0 participant data, 0 personal emails in any public file; author email appears only in git commit metadata (GitHub-exposed, standard); Lor bundle scanned clean |
| 4 | Upstream license audit | DONE (decision pending) | author code MIT; dataset CC BY 4.0 + per-study licenses (MIT/CC BY/CC0/MIT/CC BY — all permit redistribution); model Apache 2.0; paper cite-only; **no project-wide license declared** (user decision) |
| 5 | Public release candidate | DONE | staging at `privacysim-audit-work/g7_space_staging` (app.py, frozen_results.py, README, LICENSE_REVIEW, results/, reports/, scripts/, logs/, metadata/) |
| 6 | Space candidate | DONE (local) | Gradio 6.33.0; 6 tabs; all values from `frozen_results.py` (QA-verified against frozen aggregates); no credentials; no inference; cpu-basic |
| 7 | Space functionality tests | DONE (local QA) | launched locally; HTTP 200; verdict/tables/tabs verified in DOM; 0 console errors, 0 warnings; mobile 390px no horizontal overflow; screenshots captured; config contains no private refs |
| 8 | Space created on Hub | NOT DONE | name `saaga/privacysim-qwen3-27b-reproduction` checked free (existing Space: `saaga/adip-ocr-leaderboard` only) — creation awaits approval |
| 9 | Agent traces | PARTIAL | ML Intern: in-repo execution log ≠ full trace (Publish Trace pending owner); Lor: no export available; Kilo: execution log as labelled record (raw transcript export pending) |
| 10 | Logs | PARTIAL | durable records complete (bucket outputs, run_meta, append-only log, HF job logs); historical Modal generation-app job logs **unavailable** (ephemeral) — recorded, not invented |
| 11 | Reproducibility | DONE | step commands with pins in the Space + repo README; disclosed: full generation needs GPU + pinned sources; aggregate reconstruction needs the restricted export |
| 12 | Submission form | NOT AVAILABLE | TBD as of 2026-12-03 (re-check before submission) |
| 13 | Draft submission record | DONE | `metadata/draft_submission_record.json` |
| 14 | Final user approvals | PENDING | (a) license decision, (b) Space creation + visibility, (c) trace exports, (d) submission |

## Required user decisions before going public

1. **License for our original code/reports** (MIT or CC BY 4.0 recommended; must
   also ship upstream notices: MIT for author code, CC BY + per-study for dataset,
   Apache 2.0 for the model).
2. **Create the Space** (`saaga/privacysim-qwen3-27b-reproduction`) — private
   staging first, then switch to public on approval.
3. **Export agent traces**: ML Intern Publish Trace, Lor session export, Kilo UI
   export (or accept the execution log as the labelled record).
4. **Submission** once the form link appears.

## G7 visual review pack (2026-12-03, this commit)

- **PDF:** `privacysim-audit-work/g7_review_pack/PrivacySIM_G7_System_Architecture_and_Research_Review.pdf` (12 pages, A4 landscape) + copy at `Downloads/PrivacySIM_G7_System_Architecture_and_Research_Review.pdf`. sha256 `c708e90e1d0a0f138c1142929ea09d68f699b64ff8ce1c874c25223b1e7cd9a9` (2,116,810 bytes).
- **Editable sources:** 5 Mermaid diagrams (\diagrams/*.mmd\) + rendered \svg/*.svg  + HTML source \pdf_src/briefing.html\ + \PDF_ARTIFACT_MANIFEST.json\ + pack README.
- **Visual QA:** every page rendered to PNG (110 dpi) and inspected; issues found and
  fixed during QA (tiny TB-diagrams → landscape layouts; duplicated footer; per-page
  overflow). Final: no clipped text, no overlaps, single footer, 12 pages, fonts embedded.
- **Factual grounding:** every number traced to frozen checksummed artifacts; evidence
  anchors under each diagram; verification classes marked (directly verified /
  commit-anchored / historical-unavailable / pending).
- **Privacy:** pack stays local; NOT uploaded to any public repo.

