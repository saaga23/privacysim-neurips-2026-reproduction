"""Manifest audit — gates everything downstream. No GPU required.

Every structural check is a hard assertion: this exits non-zero rather than let
a later stage run on an unverified manifest. It is the only thing allowed to
certify that the no-persona and previous-experiences+privacy-attitudes arms are
the *same* participants, question for question.

Run after the `data` stage, inside the pinned repo checkout:
    python audit_manifest.py --repo /work/PrivacySIM --out /work/logs/manifest_audit.json

Corrections applied per the independent review ( Lor, 2026-12-01, section 9
items 1-4):
  * D-1  dataset revision pinned and recorded, sha256 of the data files logged
  * D-2  ground truth counted with the authors' map_value (mappable only);
         totals, per-study totals and label vocabularies reported; unmapped
         ground-truth labels reported as findings
  * D-4  uuid5 checked with the authors' own derivation (_row_uuid5) and made
         fatal
  * D-5  persona checks on every row: prompts must equal the authors' builder
         output exactly; persona block identical outside the two facet lines;
         "Not provided." placeholder counts asserted per row
Pre-declared (decision D-013, from review D-3): question-count mismatches
against the documented 10/10/10/7/10 are recorded findings, not blockers;
`--strict-counts` keeps the old fatal behaviour. A participant with zero raw
questions stays fatal.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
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
PINNED_DATASET_REVISION = "5de159f00bfac2ca2e7f4a50698ead7baf16d6bd"
TOTAL_MAPPABLE_EXPECTED = 9400  # 4 studies x 200 x 10 + 200 x 7 (paper section 3.2)
EUAU_INCLUDED = ["previous_experiences", "privacy_attitudes"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_process_module(repo: Path):
    path = repo / "scripts" / "process_datasets.py"
    spec = importlib.util.spec_from_file_location("pd_scripts", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def norm(s) -> str:
    return str(s).strip().lower()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=Path("/work/PrivacySIM"))
    ap.add_argument("--out", type=Path, default=Path("/work/logs/manifest_audit.json"))
    ap.add_argument("--dataset-revision", default=PINNED_DATASET_REVISION,
                    help="dataset revision the data stage was pinned to (recorded, not re-fetched)")
    ap.add_argument("--strict-counts", action="store_true",
                    help="treat a paper/dataset question-count mismatch as fatal instead of a finding")
    args = ap.parse_args()

    repo = args.repo
    sys.path.insert(0, str(repo))
    from src.evaluation import parse_user_responses, is_q_key, map_value  # authors' parser/scorer

    ds = pd.read_csv(repo / "data" / "dataset.csv")
    prompts = pd.read_csv(repo / "data" / "dataset_with_prompts.csv")
    pd_mod = load_process_module(repo)

    report = {"checks": {}, "findings": {}, "ok": False}

    def check(name, condition, detail):
        report["checks"][name] = {"pass": bool(condition), "detail": detail}
        if not condition:
            print(json.dumps(report, indent=2, default=str))
            raise SystemExit(f"AUDIT FAILED: {name} -> {detail}")

    def finding(name, detail):
        report["findings"][name] = detail

    # 0. provenance (D-1): pinned revision, data-file hashes, author code commit
    report["dataset_revision"] = args.dataset_revision
    report["dataset_revision_is_pinned"] = args.dataset_revision == PINNED_DATASET_REVISION
    file_hashes = {}
    for name in ["dataset.csv", "dataset_with_prompts.csv", "prompts_2types.csv"]:
        p = repo / "data" / name
        if p.exists():
            file_hashes[name] = sha256_file(p)
    report["data_file_sha256"] = file_hashes
    try:
        commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        commit = "unknown (git unavailable)"
    report["author_code_commit"] = commit

    # 1. sample size and composition
    check("dataset_rows", len(ds) == 1000, len(ds))
    per_domain = ds["domain"].astype(str).str.strip().str.lower().value_counts().to_dict()
    check("five_studies", set(per_domain) == set(EXPECTED_DOMAINS), per_domain)
    check("200_per_study", all(v == PER_STUDY for v in per_domain.values()), per_domain)
    report["participants_per_study"] = per_domain

    # 2. participant identity
    check("uuid_unique", ds["uuid"].is_unique, int(ds["uuid"].nunique()))

    # 3. question counts per participant — raw (Q-keys) and mappable (D-2)
    parsed = ds["responses"].map(parse_user_responses)
    raw_q = parsed.map(lambda d: len([k for k in d if is_q_key(k)]))
    ds = ds.assign(n_q=raw_q)

    mappable_q = []
    vocab_by_domain = {d: Counter() for d in EXPECTED_DOMAINS}
    unmapped_labels = {d: Counter() for d in EXPECTED_DOMAINS}
    zero_mappable = 0
    for (_, row), resp in zip(ds.iterrows(), parsed):
        dom = norm(row["domain"])
        n_map = 0
        for k, v in resp.items():
            if not is_q_key(k):
                continue
            vocab_by_domain[dom][str(v)] += 1
            if map_value(row["domain"], v) is not None:
                n_map += 1
            else:
                unmapped_labels[dom][str(v)] += 1
        mappable_q.append(n_map)
        zero_mappable += int(n_map == 0)
    ds = ds.assign(n_q_mappable=mappable_q)

    q_by_domain = ds.groupby(ds["domain"].astype(str).str.strip().str.lower())[
        ["n_q", "n_q_mappable"]].agg(["min", "max", "mean", "sum"])
    q_table = {
        k: {
            "raw": {"min": int(r[("n_q", "min")]), "max": int(r[("n_q", "max")]),
                    "sum": int(r[("n_q", "sum")])},
            "mappable": {"min": int(r[("n_q_mappable", "min")]),
                         "max": int(r[("n_q_mappable", "max")]),
                         "sum": int(r[("n_q_mappable", "sum")]),
                         "mean": round(float(r[("n_q_mappable", "mean")]), 3)},
        }
        for k, r in q_by_domain.iterrows()
    }
    report["questions_per_participant"] = q_table
    report["ground_truth_label_vocabulary"] = {
        d: dict(c.most_common()) for d, c in vocab_by_domain.items()
    }
    total_mappable = int(ds["n_q_mappable"].sum())
    report["mappable_ground_truth_total"] = total_mappable
    report["mappable_ground_truth_expected"] = TOTAL_MAPPABLE_EXPECTED
    report["unmapped_ground_truth_labels"] = {
        d: dict(c.most_common()) for d, c in unmapped_labels.items() if c
    }
    if total_mappable != TOTAL_MAPPABLE_EXPECTED:
        finding("mappable_total_differs_from_paper", {
            "expected": TOTAL_MAPPABLE_EXPECTED, "actual": total_mappable,
            "note": "NaN/None/label-less ground truth is dropped by the authors' scorer; "
                    "recorded per review D-2, not fatal",
        })
    if any(unmapped_labels.values()):
        finding("unmapped_ground_truth_labels_present", {
            "note": "these labels can never match a model answer under the authors' scorer",
        })
    if zero_mappable:
        finding("participants_with_zero_mappable_ground_truth", {
            "count": zero_mappable,
            "note": "the authors' scorer drops such users from the mean entirely",
        })
    # Counts are VERIFIED here, not assumed: the audit reports what the release
    # actually contains and records a mismatch with the documented 10/10/10/7/10
    # as a finding about the paper/dataset pair rather than crashing on it
    # (pre-declared decision D-013; --strict-counts restores the fatal behaviour).
    count_findings = {}
    for dom, documented in EXPECTED_DOMAINS.items():
        actual = q_table[dom]["raw"]
        check(f"question_count_uniform[{dom}]", actual["min"] == actual["max"], actual)
        count_findings[dom] = {
            "documented": documented,
            "actual": actual,
            "match": actual["min"] == documented and actual["max"] == documented,
        }
    report["question_count_findings"] = count_findings
    mismatched = sorted(d for d, v in count_findings.items() if not v["match"])
    report["question_count_mismatches"] = mismatched
    if mismatched:
        finding("question_counts_differ_from_documented", mismatched)
    if mismatched and args.strict_counts:
        print(json.dumps(report, indent=2, default=str))
        raise SystemExit(f"AUDIT FAILED (--strict-counts): counts differ from documented for {mismatched}")
    check("no_participant_without_questions", (ds["n_q"] > 0).all(), int((ds["n_q"] == 0).sum()))

    # 4. persona facets available to the prompt builder (authors' semantics),
    #    plus the stricter healthcare PE check reported as a finding (D-5)
    informative = ds.apply(
        lambda r: pd_mod._is_informative_text(r["previous_experiences"])
        and pd_mod._is_informative_text(r["privacy_attitudes"]),
        axis=1,
    )
    check("euau_facets_available_for_all", bool(informative.all()), int((~informative).sum()))
    hc = ds[ds["domain"].astype(str).str.strip().str.lower() == "llm healthcare consultation"]
    if len(hc):
        strict_pe = hc["previous_experiences"].map(pd_mod._is_informative_previous_experiences)
        report["healthcare_pe_strictly_informative"] = f"{int(strict_pe.sum())}/{len(hc)}"
        if not strict_pe.all():
            finding("healthcare_previous_experiences_not_strictly_informative",
                    f"{int((~strict_pe).sum())}/{len(hc)} rows have only trivial PE content")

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

    # 7. the two arms differ in exactly the intended persona facets (D-5, every row)
    merged = none_df.merge(euau_df, on="uuid", suffixes=("_none", "_euau"))
    check("join_row_count", len(merged) == 1000, len(merged))
    same_resp = (merged["responses_none"].astype(str) == merged["responses_euau"].astype(str)).all()
    same_q = (merged["questionnaire_none"].astype(str) == merged["questionnaire_euau"].astype(str)).all()
    check("ground_truth_identical_across_arms", bool(same_resp and same_q), None)

    bad_structure = []
    bad_none_reconstruction = []
    bad_euau_reconstruction = []
    bad_placeholders = []
    bad_persona_block = []
    bad_verbatim = []
    for _, row in merged.iterrows():
        # The merge suffixes every arm-conflicting column (domain, responses,
        # questionnaire, prompt fields); reconstruct each arm from ITS OWN values.
        # Unconflicted columns (persona facets, user_id, uuid, ...) are shared.
        row_none, row_euau = {}, {}
        for k in merged.columns:
            if k.endswith("_none"):
                row_none[k[: -len("_none")]] = row[k]
            elif k.endswith("_euau"):
                row_euau[k[: -len("_euau")]] = row[k]
            else:
                row_none[k] = row[k]
                row_euau[k] = row[k]

        resp = parse_user_responses(row["responses_none"])
        user_keys = [k for k in resp if is_q_key(k)]

        # 7a. output structure declared in the prompt == the participant's own keys
        # (key SET equality; the authors' example preserves their own key order)
        example = pd_mod._format_structure_example(row["responses_none"])
        try:
            declared = list(json.loads(example).keys())
        except Exception:
            declared = []
        if sorted(declared, key=lambda k: int(str(k)[1:])) != sorted(user_keys, key=lambda k: int(str(k)[1:])):
            bad_structure.append(row["uuid"])

        # 7b. stored prompts must equal the authors' builder output exactly (D-5)
        try:
            expected_none = pd_mod._build_response_prompt(row_none, [])
            if str(row["llm_prompt_none"]) != expected_none:
                bad_none_reconstruction.append(row["uuid"])
            expected_euau = pd_mod._build_response_prompt(row_euau, list(EUAU_INCLUDED))
            if str(row["llm_prompt_euau"]) != expected_euau:
                bad_euau_reconstruction.append(row["uuid"])
        except Exception as e:  # builder crashed: stored prompts cannot be certified
            bad_none_reconstruction.append(f"{row['uuid']}:builder-error:{e}")

        # 7c. "Not provided." placeholder counts per row (none: 3 facets, euau: 1)
        if int(str(row["llm_prompt_none"]).count("Not provided.")) != 3:
            bad_placeholders.append(f"{row['uuid']}:none={int(str(row['llm_prompt_none']).count('Not provided.'))}")
        if int(str(row["llm_prompt_euau"]).count("Not provided.")) != 1:
            bad_placeholders.append(f"{row['uuid']}:euau={int(str(row['llm_prompt_euau']).count('Not provided.'))}")

        # 7d. prompts identical outside the persona block; inside it only the two
        # facet lines differ; the demographics line is untouched
        p_none, p_euau = str(row["llm_prompt_none"]), str(row["llm_prompt_euau"])
        head_none, _, tail_none = p_none.partition("USER PRIVACY PERSONA")
        head_euau, _, tail_euau = p_euau.partition("USER PRIVACY PERSONA")
        persona_none, _, rest_none = tail_none.partition("TASK & CONSTRAINTS")
        persona_euau, _, rest_euau = tail_euau.partition("TASK & CONSTRAINTS")
        if head_none != head_euau or rest_none != rest_euau:
            bad_persona_block.append(f"{row['uuid']}:outside-persona-differs")
        else:
            demo_none = [l for l in persona_none.splitlines() if l.startswith("- Domain Context:")
                         or l.startswith("- Demographics:")]
            demo_euau = [l for l in persona_euau.splitlines() if l.startswith("- Domain Context:")
                         or l.startswith("- Demographics:")]
            if demo_none != demo_euau:
                bad_persona_block.append(f"{row['uuid']}:demographics-line-differs")

        # 7e. Eu+Au prompt must carry the two facet values verbatim (dataset.csv)
        if pd_mod._clean_text(row_euau.get("previous_experiences")) not in p_euau:
            bad_verbatim.append(f"{row['uuid']}:pe")
        if pd_mod._clean_text(row_euau.get("privacy_attitudes")) not in p_euau:
            bad_verbatim.append(f"{row['uuid']}:pa")

    check("output_structure_matches_questionnaire", not bad_structure, bad_structure[:5])
    check("none_prompt_matches_authors_builder", not bad_none_reconstruction, bad_none_reconstruction[:5])
    check("euau_prompt_matches_authors_builder", not bad_euau_reconstruction, bad_euau_reconstruction[:5])
    check("placeholder_counts_per_row", not bad_placeholders, bad_placeholders[:5])
    check("prompts_differ_only_in_persona_facets", not bad_persona_block, bad_persona_block[:5])
    check("euau_carries_pe_and_pa_verbatim", not bad_verbatim, bad_verbatim[:5])
    check("euau_differs_from_none", bool((merged["llm_prompt_none"] != merged["llm_prompt_euau"]).all()), None)

    # 8. uuid5 derivation — the authors' own function, fatal (D-4)
    derived_ok = sum(str(pd_mod._row_uuid5(r)) == str(r["uuid"]) for _, r in ds.iterrows())
    check("uuid5_derivation_matches_author_code", derived_ok == len(ds), f"{derived_ok}/{len(ds)}")
    report["uuid5_derivation_matches"] = f"{derived_ok}/{len(ds)}"

    report["ok"] = True
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, default=str))
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
