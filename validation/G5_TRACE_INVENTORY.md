# Agent-trace inventory — updated 2026-12-04 (BOTH traces ingested)

| Agent | Evidence | Status | Location |
|---|---|---|---|
| **Lor** | Native session trace | **VERIFIED** (653 events; completeness: partial coverage, cutoff documented) | `saaga/privacysim-repro-traces` → `lor_privacysim_session/` (native JSONL + STS + transcript + indexes + reports) @ `01d054db…` |
| **ML Intern** | Native session trace | **VERIFIED** (chat-ui-conversation-trace v1; 27 messages, 98+38 tool calls, 205 tool-result outputs; limitations documented) | same dataset → `mlintern_privacysim_session/` (sanitized native derivative + STS + reports) |
| **Kilo** | Native session trace | **PENDING** — UI export needed (owner) | — |
| Kilo | Execution log (separate category, NOT a trace) | AVAILABLE | `logs/EXECUTION_LOG.md` (50 entries) |

## Lor trace — verification summary (2026-12-04)
- Readback of the 7 published `lor_privacysim_session/` files vs ingestion manifest: **7/7 OK**, dataset private, revision `2b40905d` (after STS uploads).
- Native export intact: 653 valid JSONL events (0 parse errors), 17 user / 17 assistant messages, 151 tool calls, 150 tool results, 117/117 shell logs, 99 reasoning events redacted by design, 1 in-flight result, post-cutoff packaging turn absent.
- **Completeness line:** `Native trace verified — partial coverage, cutoff documented.` (added to the completeness report on the dataset).
- STS derivative `lor_session_sts.jsonl` (393 lines): schema-validated (header + envelopes + roles + toolCalls + toolCallId + epoch-ms timestamps + model; no fake result for the in-flight call; reasoning not exposed). Mapping report documents 653 → 392 represented + 99 reasoning + 143 metrics + 18 extension + 1 tool_definitions excluded.
- Privacy: two passes (Lor 348 + Kilo 1,667 username redactions); reconciliation: 1,685 detected = 1,667 replaced in 19 sanitized copies + 18 in private-only files never packaged. Trace files have 0 username occurrences; 0 pseudonym overlap.

## ML Intern trace — verification summary (2026-12-04)
- Source: `Downloads\6b0dc8b03d71be06a6a5d9c3-reproduce-or-falsify-this-claim.json`
  (2,827,703 B; sha256 `acf277cb5a72a28193f52504d1a6e124564bcee0e18c05753a02591c033389de`;
  note: the brief cited `…d9c-…`; the actual file is `…d9c3-…` — resolved by search).
- Format: chat-ui-conversation-trace v1 (Hugging Face ML Intern platform export),
  session `6b0dc8b03d71be06a6a5d9c3` "Reproduce or falsify this claim",
  model `deepseek-ai/DeepSeek-V4.1-Flash-1017`, 2026-11-30 → 2026-12-04.
- **Classification: VERIFIED NATIVE TRACE** (platform export) with documented
  limitations: in-run calls lack captured outputs (0/98); results survive via
  message updates (205 outputs); 5 assistant stub messages are stream markers.
- Cross-checks all PASS: job IDs (6b119fea…, 6b11a2d2…), services (six
  privacysim-a100 GPU runs), commits (c4d39fb3, e8413959, e98be325), export
  sha 2709fc23…, aggregate sha 897fde3f…, file sizes matching our repo.
- **Critical privacy finding + fix:** one tool output (messages[18].updates[15])
  contained raw participant-level validation rows (original case UUIDs +
  pseudonyms + ground-truth labels). Rule R1 redacted it in the derivative
  (counted marker; event preserved). Post-scan: 0 pseudonym overlap, 0 rows.
- Sanitized derivative (`ml_intern_trace_sanitized.json`) + STS
  (`ml_intern_session_sts.jsonl`, 464 lines, 232 tool calls, 205 results,
  think-blocks → reasoningContent). Package:
  `privacysim-audit-work/ml_intern_trace_g7_evidence/` (8 files, manifests).

## Rendering test (Data Studio) — BLOCKED in this environment
- STS files are schema-validated locally (documented format).
- In-browser render could NOT be exercised: the web app requires an interactive
  login session (token cookie is not sufficient; private repo pages are masked
  as 404), and the datasets-server returns 501/404 for this private plain-file
  dataset (control: the public mirror serves 200).
- Diagnosis + verification paths recorded in
  `sts_render_verification_report.json` (in both packages and the dataset).
- **No render claim is made.** Owner can re-test in a logged-in browser, or
  after the public-release decision.

## Owner actions still required
1. Re-test trace rendering in a logged-in browser (or approve public visibility).
2. ML Intern trace: nothing more from the owner (native export received and verified).
3. Kilo trace: UI export (owner) — execution log remains the labelled fallback.
4. Award: choose Option 1 (rework default view to a one-screen explainer) vs Option 2 (Open Artifact); pick the concept; author the README explainer section.
5. Public-release approval (required for ANY award; form opens Dec 5, deadline Dec 13 23:59 AoE).
6. Organiser clarifications (org-Space ownership, durable-log acceptability) — Discord.
