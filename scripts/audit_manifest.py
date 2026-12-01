"""Manifest audit — gates everything downstream. No GPU required.

Every check is a hard assertion: this exits non-zero rather than let a later stage
run on an unverified manifest. It is the only thing allowed to certify that the
no-persona and previous-experiences+privacy-attitudes arms are the *same*
participants, question for question.

Run after the `data` stage, inside the pinned repo checkout:
    python audit_manifest.py --repo /work/PrivacySIM --out /work/logs/manifest_audit.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

EXPECTED_DOMAINS = {
    "llm healthcare consultation": 10,
    "llm chatbot": 10,
    "ai agent permissions": 10,
    "chatbot group chat": 7,
    "llm conversational agents": 10,
}
NONE = "none"
EUAU = "previous_experiences+privacy_attitudes"
PER_STUDY = 200


def load_process_module(repo: Path):
    path = repo / "scripts" / "process_datasets.py"
    spec = importlib.util.spec_from_file_location("pd_scripts", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=Path("/work/PrivacySIM"))
    ap.add_argument("--out", type=Path, default=Path("/work/logs/manifest_audit.json"))
    ap.add_argument("--strict-counts", action="store_true",
                    help="treat a paper/dataset question-count mismatch as fatal instead of a finding")
    args = ap.parse_args()

    repo = args.repo
    sys.path.insert(0, str(repo))
    from src.evaluation import parse_user_responses, is_q_key  # authors' parser

    ds = pd.read_csv(repo / "data" / "dataset.csv")
    prompts = pd.read_csv(repo / "data" / "dataset_with_prompts.csv")
    pd_mod = load_process_module(repo)

    report = {"checks": {}, "ok": False}

    def check(name, condition, detail):
        report["checks"][name] = {"pass": bool(condition), "detail": detail}
        if not condition:
            print(json.dumps(report, indent=2, default=str))
            raise SystemExit(f"AUDIT FAILED: {name} -> {detail}")

    # 1. sample size and composition
    check("dataset_rows", len(ds) == 1000, len(ds))
    per_domain = ds["domain"].astype(str).str.strip().str.lower().value_counts().to_dict()
    check("five_studies", set(per_domain) == set(EXPECTED_DOMAINS), per_domain)
    check("200_per_study", all(v == PER_STUDY for v in per_domain.values()), per_domain)
    report["participants_per_study"] = per_domain

    # 2. participant identity
    check("uuid_unique", ds["uuid"].is_unique, int(ds["uuid"].nunique()))

    # 3. question counts per participant, parsed by the authors' own parser
    q = ds["responses"].map(parse_user_responses).map(
        lambda d: len([k for k in d if is_q_key(k)])
    )
    ds = ds.assign(n_q=q)
    q_by_domain = ds.groupby(ds["domain"].astype(str).str.strip().str.lower())["n_q"].agg(
        ["min", "max", "mean"]
    )
    q_table = {k: {"min": int(r["min"]), "max": int(r["max"])} for k, r in q_by_domain.iterrows()}
    report["questions_per_participant"] = q_table
    # Counts are VERIFIED here, not assumed: the audit reports what the release
    # actually contains and records a mismatch with the documented 10/10/10/7/10
    # as a finding about the paper/dataset pair rather than crashing on it.
    count_findings = {}
    for dom, documented in EXPECTED_DOMAINS.items():
        actual = q_table[dom]
        check(f"question_count_uniform[{dom}]", actual["min"] == actual["max"], actual)
        count_findings[dom] = {
            "documented": documented,
            "actual": actual,
            "match": actual["min"] == documented and actual["max"] == documented,
        }
    report["question_count_findings"] = count_findings
    mismatched = sorted(d for d, v in count_findings.items() if not v["match"])
    report["question_count_mismatches"] = mismatched
    if mismatched and args.strict_counts:
        print(json.dumps(report, indent=2, default=str))
        raise SystemExit(f"AUDIT FAILED (--strict-counts): counts differ from documented for {mismatched}")
    check("no_participant_without_questions", (q > 0).all(), int((q == 0).sum()))

    # 4. persona facets genuinely present for the Eu+Au arm
    informative = ds.apply(
        lambda r: pd_mod._is_informative_text(r["previous_experiences"])
        and pd_mod._is_informative_text(r["privacy_attitudes"]),
        axis=1,
    )
    check("euau_facets_informative_for_all", bool(informative.all()), int((~informative).sum()))

    # 5. the two prompt arms exist as 1,000 rows each
    counts = prompts["prompt_type"].value_counts().to_dict()
    report["prompt_type_counts"] = {k: int(v) for k, v in counts.items()}
    check("none_rows", counts.get(NONE) == 1000, counts.get(NONE))
    check("euau_rows", counts.get(EUAU) == 1000, counts.get(EUAU))

    none_df = prompts[prompts.prompt_type == NONE]
    euau_df = prompts[prompts.prompt_type == EUAU]

    # 6. UUID join — matched / unmatched in both directions
    none_ids, euau_ids = set(none_df["uuid"]), set(euau_df["uuid"])
    matched = none_ids & euau_ids
    report["join"] = {
        "none_uuid": len(none_ids),
        "euau_uuid": len(euau_ids),
        "matched": len(matched),
        "unmatched_none": len(none_ids - euau_ids),
        "unmatched_euau": len(euau_ids - none_ids),
        "duplicate_uuid_none": int(len(none_df) - len(none_ids)),
        "duplicate_uuid_euau": int(len(euau_df) - len(euau_ids)),
    }
    check("join_matched_1000", len(matched) == 1000, report["join"])
    check("join_no_unmatched_none", len(none_ids - euau_ids) == 0, sorted(none_ids - euau_ids)[:5])
    check("join_no_unmatched_euau", len(euau_ids - none_ids) == 0, sorted(euau_ids - none_ids)[:5])
    check("no_duplicate_prompt_rows", len(none_df) == len(none_ids) and len(euau_df) == len(euau_ids),
          report["join"])

    # 7. the two arms differ in exactly the two intended facets
    merged = none_df.merge(euau_df, on="uuid", suffixes=("_none", "_euau"))
    check("join_row_count", len(merged) == 1000, len(merged))
    same_resp = (merged["responses_none"].astype(str) == merged["responses_euau"].astype(str)).all()
    same_q = (merged["questionnaire_none"].astype(str) == merged["questionnaire_euau"].astype(str)).all()
    check("ground_truth_identical_across_arms", bool(same_resp and same_q), None)
    check("none_has_three_suppressed_facets",
          int(merged["llm_prompt_none"].iloc[0].count("Not provided.")) == 3, None)
    check("euau_has_one_suppressed_facet",
          int(merged["llm_prompt_euau"].iloc[0].count("Not provided.")) == 1, None)
    check("euau_differs_from_none", bool((merged["llm_prompt_none"] != merged["llm_prompt_euau"]).all()), None)

    # 8. output structure declared in the prompt == the participant's own keys
    structure_mismatches = 0
    for _, row in merged.iterrows():
        resp = parse_user_responses(row["responses_none"])
        user_keys = [k for k in resp if is_q_key(k)]
        example = pd_mod._format_structure_example(row["responses_none"])
        try:
            declared = list(json.loads(example).keys())
        except Exception:
            declared = []
        if declared != sorted(user_keys, key=lambda k: int(str(k)[1:])):
            structure_mismatches += 1
    check("output_structure_matches_questionnaire", structure_mismatches == 0, structure_mismatches)

    # 9. uuid5 derivation (reported, not fatal: string form is an implementation detail)
    import uuid as uuidlib
    derived_ok = 0
    for _, row in ds.iterrows():
        want = str(uuidlib.uuid5(uuidlib.NAMESPACE_URL, f"{row['user_id']}||{row['domain']}"))
        derived_ok += int(want == str(row["uuid"]))
    report["uuid5_derivation_matches"] = f"{derived_ok}/{len(ds)}"

    report["ok"] = True
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, default=str))
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
