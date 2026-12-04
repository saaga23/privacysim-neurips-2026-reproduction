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

## G7 compliance gap audit + corrections (2026-12-03, E-050)

| Item | Status | Evidence |
|---|---|---|
| A: dataset question counts corrected (healthcare 10, permissions 10, chatbot 10, group chat 7, conversational 10 → 9,400 rows/run) | DONE | audited from the pinned export (56,400 rows): 12,000/12,000/8,400/12,000/12,000 per study |
| B: generation totals clarified (2,000/seed-pair × 3 = 6,000) | DONE | PDF p.2/p.4 |
| C: export in BOTH private repos stated | DONE | PDF p.3 + privacy map |
| D: scorer semantics (intersection denominator; unanswered excluded; strict = missing wrong) | DONE | PDF p.7 |
| E: statistical origin labels; exact χ² formula (CI for σ at k=3: [0.18, 2.19] pp via χ²₀.₀₂₅,₂=0.0506); exploratory label; decision rule untouched | DONE | PDF p.6/p.12 (bound verified numerically before insertion) |
| F: per-run actual config table from run_meta.json ×6 (walls 1,564-6,962 s; deviations + identical-to-authors listed) | DONE | PDF p.4 + metadata/generation_config_table.json in the Space |
| G: internal G5/G6 → official VERIFIED mapping (directional claim, disclosures; not all 8 models) | DONE | PDF p.6 |
| End-to-end runner in the Space | DONE (safe paths tested: py_compile 0, dry-run 0; no inference launched) | run_experiment.py + run_config.toml + RUN_EXPERIMENT.md @ Space |
| Sanitized per-run log bundle | DONE | logs/runs/*.sanitized.json ×6 + BUNDLE_README.json (original vs reconstructed labelled; ephemeral gap declared) |
| Organiser questions prepared | DONE | draft_submission_record.json rev 3 (org-Space acceptability, structured-log acceptability, deadline timezone) |
| Admin checks | DONE (read-only) | account saaga write-role; org member=True; org Space publishing verified working; form still TBD |
| Trace export instructions for owner | DONE | metadata/TRACE_EXPORT_INSTRUCTIONS.md in the Space; no trace published; no user-only action simulated |
| Final secret/privacy scan | PASS | 0 hits across Space staging + PDF sources after removing a stray dry-run clone; Space verified 38 files, no upstream/.git leakage |
| Public release / submission | NOT DONE (boundary held) | Space remains private @ ec607d29; nothing submitted |

PDF updated to Rev 1.1 (sha256 aeb33132dec1237f86f0329a368e733d4331efca0743bdb72d5388f473327f42, 12 pages); Rev 1.1 copy saved to Downloads under ..._rev1.1.pdf because the owner has Rev 1.0 open in a viewer (overwrite blocked by file lock — replace both files when convenient).

## G7 final pre-submission validation (2026-12-03, E-051) — NO PUBLICATION

| Check | Status | Evidence |
|---|---|---|
| Mocked integration test of run_experiment.py (CPU only; synthetic non-participant fixtures; git/paid interfaces stubbed) | PASS 8/8 | tests/test_runner_mocked_integration.py (in the Space): stage order audit→GPU→score verified; missing creds block paid stage (rc=2, zero subprocess calls); credentials env-only (never in argv); audit failure blocks GPU; interrupted run → manifest completed=false + missing-files list; mocked recovery completes manifest; no participant data/UUIDs in manifest |
| Stage 8 integrity manifest made real (was documentation-only) | DONE | run_experiment.py stage_manifest(): hashes local artifacts, flags missing expected files, never false-success |
| Runner documentation upgraded | DONE | RUN_EXPERIMENT.md: one command, exact env versions, env-var credentials, hardware, measured cost (.74/), Modal account requirements, output tree, hash validation commands, verdict interpretation, public-repro vs private-validation distinction |
| Results provenance audit | PASS | every Space statistic now origin-labelled (Kilo G4 frozen / Lor frozen / ML frozen / post-freeze diagnostic); bootstrap + Wilcoxon configurations never merged unlabeled; VERIFIED mapping with paper/reconstructed/differences/scope/persisted-output qualification; NOT all-8-models claim |
| Trace handoff | PREPARED | TRACE_EXPORT_INSTRUCTIONS.md rewritten as owner checklists (M1-M8/L1-L8/K1-K3); no user action simulated; dataset layout + card planned |
| Organiser clarifications | DRAFTED | ORGANISER_CLARIFICATION_REQUESTS.md: Q1 durable-records-as-logs, Q2 org-Space ownership, Q3 deadline timezone (org page: deadline Dec 13, no timezone published for submission cutoff; form TBD; winners TBD), Q4 trace dataset location |
| Space final verification | PASS | private=True; runtime RUNNING; revision efc0eed5 (40 files); 0 prohibited files; corrected content verified live (provenance table, VERIFIED mapping, group-chat 7, 9,400 rows); staging↔deployed byte-compared; final secret/PII scan 0 hits |
| PDF Rev 1.1 consistency with Space | PASS | 12 pages; key values/shas/job-id verified present in the rendered text |
| Public release / submission | NOT DONE (boundary held) | no visibility change, no public repo change, no GPU, no submission |

## G7 runner coverage + paid-compute safety review (2026-12-03, E-052)

- **Coverage:** 23/23 CPU tests pass (unittest, mocked interfaces, synthetic SYNTH-* fixtures). Every one of the 8 stages now exercised INDEPENDENTLY (not only via the order assertion): S1/S2 pins+audit (2 tests), S3 prompt construction incl. two-arm validation + builder failure (2), S4 paid gate (6 tests), S5 persistence + checkpoint restoration + tamper/interrupt detection (3), S6 scorer invocation/failure (1), S7 aggregation + pre-registered rule incl. falsified branch + aggregate↔manifest consistency (3), S8 manifest missing-files + privacy (2), plus 4 orchestration tests (success order, downstream blocking on prompts failure and on GPU failure, dry-run safety without credentials).
- **Paid-compute authorisation (new):** stage 4 is triple-gated — (a) env credentials, (b) explicit --allow-paid-compute, (c) --max-budget/PRIVACYSIM_MAX_BUDGET_USD strictly positive; preflight prints hardware/workload/rate/estimate vs budget; refuses missing/unparsable/below-budget (never invokes Modal); dry-run needs no credentials; the Gradio Space never calls stage 4 and never auto-provisions hardware.
- **Windows newline fix:** slice-vs-final byte check now LF-normalizes both sides (matches the G5 Phase-7 audit basis); the outputs_sha256.txt record stays the raw-byte hash.
- **Documentation:** RUN_EXPERIMENT.md rewritten (dry-run command, explicit paid command, env vars, hardware, measured cost + limitations, output locations, recovery behaviour, public/private output split, explicit statement that the mocked test does not establish real GPU generation).
- **Frozen results unchanged:** g4_statistics.json, ML aggregate (897fde3f… exact), Lor frozen (8a7a92d8…) re-hashed — identical. Space private @ c8d12567 (40 files); final secret/PII scan 0 hits; no paid compute launched.

## G7 Lor session-trace ingestion (2026-12-04, E-053) — NO PUBLICATION

| Check | Status | Evidence |
|---|---|---|
| Archive located + verified | DONE | Downloads\Lor_PrivacySIM_Complete_Session_Trace_Handoff.zip (1,186,375 B; sha256 8934d427…bae; 188 entries; CRC clean; no traversal/executables/symlinks) |
| Native session trace | **VERIFIED** | session_6b65cffb_events_SANITIZED.jsonl: 653 valid JSONL events (2026-12-01T20:37:45.274Z → 2026-12-04T10:06:37.173Z); 17 user + 17 assistant messages; 151 tool calls (shell 118/read 9/write 13/shell_session 8/edit 3); 150 tool results (1 in-flight at cut-off); 99 reasoning events redacted by design; 117/117 shell logs; 7/7 truncated-output files |
| Completeness limits | DOCUMENTED | events after the export cut-off absent (documented, not fabricated); 4 non-project Lor sessions excluded by Lor; zero pseudonym overlap vs the export's 1,000 participants |
| Frozen evidence re-verified from this ZIP | DONE | report sha 7d84c7b3…930b exact; frozen SHA256SUMS 6/6; package SHA256SUMS 187/187; FROZEN_AT 2026-12-03T17:10:54Z; export sha 2709fc23…; scorer 2429c8a1 |
| Privacy | PASS | Lor first pass 348 redactions; Kilo second pass 1,667 local-username redactions (godwinsunday11223 → [REDACTED: LOCAL USERNAME]); originals untouched; sanitized copies byte-compared (only-diff = username); package SHA256SUMS self-check 172/172 |
| Evidence package | DONE | privacysim-audit-work/lor_g7_evidence/ (172 files, ARTIFACT_MANIFEST + SHA256SUMS) |
| Private HF staging | DONE | saaga/privacysim-repro-traces created PRIVATE @ eb6de760 (7 files in lor_privacysim_session/, readback 7/7 byte-identical) |
| Trace inventory | UPDATED | agent-trace matrix: Lor native trace VERIFIED; ML Intern + Kilo traces still PENDING owner exports |
| Boundary | HELD | no visibility change, no public repo push of traces, Space still private, no inference/compute |

## G7 trace rendering + ML Intern trace integration (2026-12-04, E-054) — NO PUBLICATION

| Check | Status | Evidence |
|---|---|---|
| Lor dataset readback | PASS | 7/7 files vs ingestion manifest; private=True; revision 2b40905d (after STS uploads); native JSONL intact (653 events) |
| Lor STS derivative | DONE | lor_session_sts.jsonl (393 lines), schema-validated; mapping report (653 -> 392 + 261 excluded: 99 reasoning/143 metrics/18 extension/1 tool-definitions); no fake result for the in-flight call |
| Lor completeness line | DONE | 'Native trace verified — partial coverage, cutoff documented.' added to the dataset completeness report |
| Lor privacy reconciliation | PASS | 1,685 detected = 1,667 replaced (19 sanitized copies) + 18 in private-only files never packaged; trace files 0 username; 0 pseudonym overlap; two passes (348 Lor + 1,667 Kilo) |
| ML Intern source | VERIFIED | 6b0dc8b03d71be06a6a5d9c3-reproduce-or-falsify-this-claim.json (2,827,703 B; sha acf277cb...); filename note d9c vs d9c3 resolved |
| ML Intern classification | VERIFIED NATIVE TRACE | chat-ui-conversation-trace v1; 27 messages (1 sys/11 user/15 assistant), 98+38 tool calls, 205 tool-result outputs via updates, 6 agentRuns, 13 services (six G4 GPU runs); all cross-checks PASS (job IDs/commits/hashes/file sizes) |
| ML Intern privacy | PASS (critical finding fixed) | one tool output contained raw participant validation rows (original UUIDs + pseudonyms + labels); rule R1 redacted (counted marker, event preserved); post-scan 0 overlap, 0 rows; no credentials/emails/usernames found |
| ML Intern package | DONE | ml_intern_trace_g7_evidence/ (8 files): original (untouched) + sanitized derivative + STS (464 lines, 232 calls/205 results) + REDACTION_MANIFEST + AUTHENTICITY_REPORT + README + SHA256SUMS |
| Private staging | DONE | saaga/privacysim-repro-traces private @ 01d054db; lor_privacysim_session/ + mlintern_privacysim_session/ uploaded; readback verified |
| Data Studio render test | BLOCKED (diagnosed) | web app needs interactive login (token cookie insufficient; private pages 404); datasets-server 501/404 for this private dataset (control public mirror 200). Schema-validated only; NO render claim. Diagnosis + owner paths in sts_render_verification_report.json |
| Award eligibility | ASSESSED | G7_AWARD_ELIGIBILITY.md: build entry required for ANY award; Best Explainer needs single-page/one-screen/README-by-owner; recommendation Option 1 (rework existing Space default view) vs Option 2 (Open Artifact); one-Space-per-paper respected |
| Org page recheck | DONE | v20: deadline Dec 13 23:59 AoE (published); submission form opens Dec 5; no-build-no-award rule; PII scrub required for eligible submissions |
| Boundary | HELD | dataset private; Space private; no public trace push; no inference/compute |

