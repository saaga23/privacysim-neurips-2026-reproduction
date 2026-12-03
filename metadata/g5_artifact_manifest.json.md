# G5 artifact-integrity manifest (reconciliation era)

Registry of the artifacts created or verified during G5 final reconciliation
(2026-12-03). Frozen originals were never modified. All hashes are SHA-256 of
the exact bytes.

## Lor evidence (ingested from the user-provided ZIP, published private)

| Artifact | Location | Bytes | SHA-256 |
|---|---|---:|---|
| Handoff ZIP | `Downloads\lor_privacysim_handoff.zip — all Lor evidence for Kilo (aggregate only) (1).zip` | 56,541 | `07d113c671e64197a0085202682251b2176f505f26bfccdfa1a0c4f263dfba89` |
| G5_LOR_VALIDATION.md | ZIP → private repo `independent_reviews/lor/` | 20,943 | `7d84c7b3d3ea05bf2cde7c36303afca3d44ebd9e311345ba0fcbbe569070930b` |
| EXECUTION_LOG.md (Lor) | ZIP → private repo | 4,228 | `c1c9f7fecdd9630dc58fa0cb66d619f4a36fafdc2a3d4635a7d83943b0bbe7e2` |
| frozen/g5_lor_scores.json | ZIP → private repo | 13,581 | `8a7a92d877b25b64e015e9d2a8be34cd4a611f55bebc758ff943200dc32b8a25` |
| frozen/g5_lor_extras.json | ZIP → private repo | 4,012 | `fa9eefe7f619b0cce424f00c04e2cde6e44e50195b9274a0d3233ba9e9e8d604` |
| frozen/rescore.py | ZIP → private repo | 12,199 | `b2820359946c71de504903c4fce2e467b874be50683f1384613f72861ec6d16b` |
| frozen/extras.py | ZIP → private repo | 4,834 | `34d77214e5ed52355e5bbd05afff1d9ff95d1406ca41ab846d2b84b65eaebb21` |
| frozen/fetch.py | ZIP → private repo | 1,635 | `8e825f904e45b53bdf472b297e9530e8d2d6712285abd7d73e477614ca488bbb` |
| frozen/SHA256SUMS | ZIP → private repo | 478 | `8db9d93535fcda85994c85de692541920f5a05aefdfa50e105c7c21fb4753f74` |
| frozen/FROZEN_AT.txt | ZIP → private repo | 21 | `23d5976fabb830e9c55e5d119b2b4a08c4d634d74f697a7cb49db973c6d0438f` |
| post_freeze/postfreeze_wilcoxon.txt | ZIP → private repo | 190 | `b91e0e2067201fa702768a3e8657ac26f3aa2f8e47f7a65368e277846fea0947` |
| post_freeze/postfreeze_boundary.txt | ZIP → private repo | 136 | `f9f80fd5208b94cfc88b711b65040e3373b9f5862ee4d4ddff86f3453bbabe26` |
| post_freeze/postfreeze_snippets.py | ZIP → private repo | 1,870 | `debcebffd7715ab5b6c0312d7fe5e49a2dd2a2701b1eb14f74f3be1a336db65c` |
| LOR_ARTIFACT_MANIFEST.json | ZIP → private repo | 5,152 | `a9b4c0fd858eade2f632c75e8bac2cfb14be06f5fbacae6b303d630ef6503c4b` |
| README.md (bundle) | ZIP → private repo | 3,087 | `4f90758a85a94a30ed5d73677a67ce5644d8b0ce2ad1e260c09fa3af3383f00d` |
| publication_attempt_note.txt | ZIP → private repo | 358 | `8e5066f96ba13b9e4ad2a3dccf52a115cf52535d1aff0c2e17640c84d17e7f1a` |
| SHA256SUMS_ALL | ZIP → private repo | 2,363 | `eae9168a301859ac8973c9187a60f54ad9949885d4cc47af830b5ea5e2c96539` |
| HANDOFF_README.md | ZIP → private repo | 1,554 | `4834f5c288d5e977b0eba99663743b74604c3d0962c70f8fed11429ba3253e1b` |

Publication revision: `saaga/privacysim-g5-validation` @ `769e8c10cf7aa7985af5c04f4ced0f3416a50f22`
(private=True verified before and after; 17 files readback byte-identical).
Not published from the ZIP: `protocol_review/` (2 files; already canonical in the public repo as
`reviews/LOR_PROTOCOL_REVIEW.md` @ `b8e72744…`).

## ML Intern evidence (retrieved at pinned revision)

Repository `saaga/g5-ml-intern-reconstruction` (private), revision
`c4d39fb3311dc67c90106eddb7e0ea8b1c67b729` (= HEAD at retrieval; recorded both ways):

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| outputs/g5_aggregate.json | 32,275 | `897fde3f530d9a5385081bd095f7a1822a97a127f07eff7752b08bbe2689b145` |
| G5_MLINTERN_VALIDATION.md | 9,553 | `6a199caeb0430d74b4b758772658b9ce21927d066df82cd576b7f520fa00c335` |
| outputs/G5_VALIDATION_REPORT.md | 3,829 | `0c02baa3fd396887388469f44a176c1f22780eec33b3d54fbd300458e9d972c0` |
| G5_REPAIR_REPORT.md | 4,563 | `2c1418292d91b0d34ef4eca70e38cc75a495591c4003a6f6295238b3b71ffa0b` |
| G5_RUNBOOK.md | 2,284 | `a05246ffb0cd7247725a38c71c17aa9c2ae81e6c20b8bbd50cd9dbe6e48bf5bc` |
| G5_EXECUTION_LOG_2026-12-03.md | 3,526 | `29ae26a708c0e0abcaf1df807e5423dc0b663be3a1ce71816419725ade6fdadb` |
| outputs/G5_EXECUTION_LOG.json | 1,404 | `383b68f74f38bb8dd296eac5a3088650ba1464ee8fca3b86265cbbe6ea21488c` |
| g5_reconstruction.py | 20,088 | `5bbe43f45fc6c24c88b2bcdb94e3fe9cec9f6d94f861d427dfa942e4ee56f143` |
| g5_exec_frozen.py | 5,919 | `03ce17a138d939f6dcac84bb73aecc26729e63a95466a0598dbb0be30a0df6b3` |
| tests/test_g5_repairs.py | 6,578 | `adafcebc328a7a83715f8f0ec2eaac877b8c081baf4001914133ca6fa1b48fe4` |

Jobs (FatimaInstitute namespace, created by `saaga`):
- `6b11a2d29a452457e185f831` — frozen execution r3, COMPLETED, 13 s (log + metadata preserved in
  local staging; embedded runner verified).
- `6b119feaeac0109646ac6cc2` — dependency smoke r2, COMPLETED, 30 s.

## Six-run outputs (verified read-only from bucket saaga/privacysim-private)

| Run | outputs.csv SHA-256 (computed = recorded) | Slices reconstruct outputs |
|---|---|---|
| run-20261202-full-none-s42 | `163a06448ed1ffb4ac3d10cfa9ed5d41b79f52fd1d6906a5d56577c33190c9b7` | yes |
| run-20261202-full-euau-s42 | `7ac38b7a7311d61a873b3561fc649b68d8bf74004906d6efb59414cd8b94b82f` | yes |
| run-20261202-full-none-s43 | `01ffa5d287915868d735d57165a30a4d48a7616d37e0258125169c72aa319d71` | yes |
| run-20261202-full-euau-s43 | `c0324956baf4e324f138a3c8eb460454276882431ee0a2047c0bc498ee9fd072` | yes |
| run-20261202-full-none-s44 | `da7e38d7b4acc59195035a8630fff7b403d5e4534afda1750641749facf6c810` | yes |
| run-20261202-full-euau-s44 | `bf031df63c8086f5c9d4ed311bba6a131b065a2c50ec31f9350b0bafec68a2f1` | yes |

Regenerated slices inside the final outputs (0 stub rows, 0 empty answers, 0 duplicate uuids,
500 rows each): euau-s42 `00500-01000` (`0b431d5b…`), none-s44 `00500-01000` (`bdf4d983…`),
euau-s44 `00000-00500` (`a79cfe07…`).

## Kilo reconciliation deliverables (this repository, reports/)

`G5_RECONCILIATION.md`, `g5_reconciliation_aggregate.json`,
`g5_reconciliation_full_precision.json`, `g5_wilcoxon_diagnostic.json`,
`g5_wilcoxon_kilo_config_reproduction.json`, `g5_missingness_reconciliation.json`,
`g5_per_study_reconciliation.json`, `g5_slice_regeneration_audit.json`,
`g5_run_coverage_audit.json` — hashes recorded in the commit message of the
sync that adds them.

Privacy: no participant identifiers appear in any published artifact. The
missingness diagnostic published here is the sanitized variant (pseudonymous IDs
redacted; kept in the private working area only).
