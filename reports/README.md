# Reports

Audit and validation reports are added here as gates pass. Expected files:

- `PROTOCOL_REVIEW.md` — independent acceptance of the protocol
- `MANIFEST_AUDIT.md` — summary of the manifest-audit gate run
- `SMOKE_TEST.md` — smoke-test summary and measured cost projection
- `INDEPENDENT_VALIDATION.md` — separate agent's re-scoring and verdict
- `SECURITY_REVIEW.md` — pre-publication security review

Each report must state: reviewer, date, what was checked, evidence (commit
hashes, artifact paths, run IDs), and an accept/reject/needs-work verdict.
Reports reference artifacts by ID; raw outputs live on the Hugging Face Hub,
not in this repository.
