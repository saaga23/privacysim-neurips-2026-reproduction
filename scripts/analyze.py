"""Scoring and inference audit for the two PrivacySIM arms.

Uses the authors' own scorer (src/evaluation.py::evaluate_single_row, parse_*,
TOLERANCE_FRACTION) — nothing about the metric is reimplemented here. What this adds:

  * missing / unmapped / parse-error counts reported SEPARATELY (the authors'
    `compared_questions` silently drops missing and unmapped keys from the
    denominator, which can inflate accuracy);
  * a strict sensitivity variant where every missing answer counts as incorrect;
  * a paired, STUDY-STRATIFIED participant bootstrap.

    python analyze.py data/runs/qwen3.5_27B/outputs.csv /work/logs/paired_analysis.json \
        --repo /work/PrivacySIM [--out-per-row /work/logs/per_row_accuracy.csv]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def _parse_args(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out_csv", help="outputs.csv produced by user_simulation.py")
    ap.add_argument("json_out", help="where to write the analysis JSON")
    ap.add_argument("--repo", type=Path, default=Path("/work/PrivacySIM"),
                    help="pinned author repo checkout (provides src/evaluation.py)")
    ap.add_argument("--out-per-row", type=Path, default=None,
                    help="per-row accuracy CSV (default: per_row_accuracy.csv next to json_out)")
    return ap.parse_args(argv)


ARGS = _parse_args(sys.argv[1:])
sys.path.insert(0, str(ARGS.repo.resolve()))
from src.evaluation import (  # noqa: E402  (authors' implementation, unmodified)
    TOLERANCE_FRACTION,
    DOMAIN_SCORE_RANGE,
    is_q_key,
    parse_final_answers,
    parse_user_responses,
    evaluate_single_row,
)

NONE = "none"
EUAU = "previous_experiences+privacy_attitudes"
N_BOOT = 5000


def per_row(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in df.iterrows():
        domain = r.get("domain", "")
        user_q = {k: v for k, v in parse_user_responses(r.get("responses", "")).items() if is_q_key(k)}
        model_q = {k: v for k, v in parse_final_answers(r.get("final_answer", "")).items() if is_q_key(k)}
        ev = evaluate_single_row(domain, r.get("responses", ""), r.get("final_answer", ""))

        matched_keys = set(user_q) & set(model_q)
        missing = len(user_q) - len(matched_keys)          # never answered at all
        # every matched key is either compared or unmapped
        assert ev.compared_questions + ev.unmapped_count == len(matched_keys), (
            domain, ev.compared_questions, ev.unmapped_count, len(matched_keys))

        rows.append(
            dict(
                uuid=r["uuid"],
                domain=domain,
                prompt_type=r["prompt_type"],
                n_user_q=len(user_q),
                n_compared=ev.compared_questions,
                missing=missing,
                unmapped=ev.unmapped_count,
                parse_error=int(ev.parse_error),
                matches=ev.tolerance_match_count,
                acc=100.0 * ev.tolerance_match_count / ev.compared_questions
                if ev.compared_questions > 0 else np.nan,
                # strict: any missing or unmapped question is scored wrong
                acc_strict=100.0 * ev.tolerance_match_count / len(user_q)
                if len(user_q) > 0 else np.nan,
                answer_empty=int(not str(r.get("final_answer", "")).strip()),
            )
        )
    out = pd.DataFrame(rows)
    assert (
        out.n_compared + out.unmapped + out.missing == out.n_user_q
    ).all(), "question accounting does not reconcile"
    return out


def study_means(pr: pd.DataFrame, col: str) -> pd.Series:
    """Mean over participants within each study (equal n per study -> equal weight)."""
    return pr.groupby(["prompt_type", "domain"])[col].mean()


def stratified_bootstrap(pr: pd.DataFrame, col: str, n_boot: int = N_BOOT, seed: int = 42):
    """Paired bootstrap: resample participants WITHIN each study, keep study sizes fixed,
    recompute the 5-study mean for each arm on the same resampled participants."""
    rng = np.random.default_rng(seed)
    wide = pr.pivot_table(index=["domain", "uuid"], columns="prompt_type",
                          values=col, aggfunc="first")
    if NONE not in wide or EUAU not in wide:
        return None
    wide = wide.dropna(subset=[NONE, EUAU])
    by_study = {d: wide.xs(d, level="domain") for d in wide.index.get_level_values("domain").unique()}

    point = float(np.mean([g[EUAU].mean() - g[NONE].mean() for g in by_study.values()]))
    boots = np.empty(n_boot)
    for b in range(n_boot):
        diffs = []
        for g in by_study.values():
            idx = rng.integers(0, len(g), len(g))
            s = g.iloc[idx]
            diffs.append(s[EUAU].mean() - s[NONE].mean())
        boots[b] = float(np.mean(diffs))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return dict(
        point=point,
        ci95=[float(lo), float(hi)],
        frac_positive=float((boots > 0).mean()),
        n_pairs=int(len(wide)),
        per_study={
            str(d): dict(n=int(len(g)), none=float(g[NONE].mean()), euau=float(g[EUAU].mean()),
                         gain=float(g[EUAU].mean() - g[NONE].mean()))
            for d, g in by_study.items()
        },
    )


def main(out_csv: str, json_out: str) -> None:
    df = pd.read_csv(out_csv)
    pr = per_row(df)
    per_row_path = ARGS.out_per_row or (Path(json_out).parent / "per_row_accuracy.csv")
    pr.to_csv(per_row_path, index=False)

    summary = (
        pr.groupby(["prompt_type", "domain"])
        .agg(n=("uuid", "size"), acc=("acc", "mean"), acc_strict=("acc_strict", "mean"),
             compared=("n_compared", "mean"), missing=("missing", "sum"),
             unmapped=("unmapped", "sum"), parse_errors=("parse_error", "sum"),
             empty=("answer_empty", "sum"))
        .reset_index()
    )
    all_dom = (
        pr.groupby("prompt_type")
        .agg(n=("uuid", "size"), acc=("acc", "mean"), acc_strict=("acc_strict", "mean"),
             compared=("n_compared", "mean"), missing=("missing", "sum"),
             unmapped=("unmapped", "sum"), parse_errors=("parse_error", "sum"),
             empty=("answer_empty", "sum"), rows_with_zero_compared=("n_compared", lambda s: int((s == 0).sum())))
        .reset_index()
    )

    boot_primary = stratified_bootstrap(pr, "acc")
    boot_strict = stratified_bootstrap(pr, "acc_strict")

    print("\n=== tolerance accuracy (%), per study x prompt type ===")
    print(summary.pivot(index="domain", columns="prompt_type", values="acc").round(2).to_string())
    print("\n=== 5-study mean (authors' aggregation) ===")
    print(all_dom.round(3).to_string(index=False))
    print(f"\ntau = {TOLERANCE_FRACTION} x scale width -> per-domain tolerance "
          f"{ {k: round(TOLERANCE_FRACTION * v, 3) for k, v in DOMAIN_SCORE_RANGE.items()} }")
    print("\n=== missing / unmapped / parse-error, by arm ===")
    print(pr.groupby("prompt_type")[["missing", "unmapped", "parse_error", "answer_empty"]]
          .sum().to_string())

    for name, res in (("primary (authors' denominator)", boot_primary),
                      ("strict (missing counted wrong)", boot_strict)):
        print(f"\n=== paired, study-stratified bootstrap: {name} ===")
        if res is None:
            print("insufficient paired rows")
            continue
        print(f"n pairs {res['n_pairs']} | gain {res['point']:+.2f} pp "
              f"95% CI [{res['ci95'][0]:+.2f}, {res['ci95'][1]:+.2f}] "
              f"P(gain>0)={res['frac_positive']:.3f}")
        for d, v in res["per_study"].items():
            print(f"  {d:32s} n={v['n']:4d} none={v['none']:6.2f} euau={v['euau']:6.2f} "
                  f"gain={v['gain']:+.2f}")

    Path(json_out).parent.mkdir(parents=True, exist_ok=True)
    Path(json_out).write_text(json.dumps(dict(
        tolerance_fraction=TOLERANCE_FRACTION,
        all_domains=all_dom.to_dict(orient="records"),
        per_study=summary.to_dict(orient="records"),
        missing_unmapped_parse=pr.groupby("prompt_type")[
            ["missing", "unmapped", "parse_error", "answer_empty"]].sum().to_dict(orient="index"),
        bootstrap_primary=boot_primary,
        bootstrap_strict=boot_strict,
    ), indent=2, default=float))
    print(f"\nwrote {json_out}")


if __name__ == "__main__":
    main(ARGS.out_csv, ARGS.json_out)
