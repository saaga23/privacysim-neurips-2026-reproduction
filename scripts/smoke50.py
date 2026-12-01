"""Stratified 50-prompt paired smoke test.

5 participants x 5 studies x 2 prompt arms = 50 prompts, so both arms and all five
studies are represented before a single full-run credit is spent.

It reuses the authors' own vLLM construction (`src/user_simulation.build_llm`) and the
same sampling parameters, and additionally records what the authors' script discards:
finish_reason (truncation), prompt/completion token counts, and wall-clock — which is
what turns the full-run cost from a guess into arithmetic.

    python smoke50.py --repo /work/PrivacySIM --input-csv data/prompts_2types.csv \
        --out-csv /work/logs/smoke50_outputs.csv --max-tokens 1024
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from argparse import Namespace
from pathlib import Path

import pandas as pd

NONE = "none"
EUAU = "previous_experiences+privacy_attitudes"
A100_HOURLY = 2.50


def select_pairs(df: pd.DataFrame, per_study: int, seed: int) -> pd.DataFrame:
    """Deterministic: per study, take `per_study` uuids present in BOTH arms."""
    picked = []
    for domain, g in df.groupby("domain"):
        ids_none = set(g.loc[g.prompt_type == NONE, "uuid"])
        ids_euau = set(g.loc[g.prompt_type == EUAU, "uuid"])
        both = sorted(ids_none & ids_euau)
        chosen = pd.Series(both).sample(n=min(per_study, len(both)), random_state=seed).tolist()
        picked.extend(chosen)
    sub = df[df.uuid.isin(picked)].copy()
    sub = sub.sort_values(["domain", "uuid", "prompt_type"]).reset_index(drop=True)
    return sub


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=Path("/work/PrivacySIM"))
    ap.add_argument("--input-csv", type=Path, default=Path("/work/PrivacySIM/data/prompts_2types.csv"))
    ap.add_argument("--out-csv", type=Path, default=Path("/work/logs/smoke50_outputs.csv"))
    ap.add_argument("--model", default="Qwen/Qwen3.5-27B")
    ap.add_argument("--per-study", type=int, default=5)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--top-k", type=int, default=20)
    ap.add_argument("--max-model-len", type=int, default=8192)
    ap.add_argument("--max-num-seqs", type=int, default=128)
    ap.add_argument("--gpu-memory-utilization", type=float, default=0.90)
    ap.add_argument("--tensor-parallel-size", type=int, default=1)
    ap.add_argument("--enable-thinking", default="false")
    args = ap.parse_args()

    sys.path.insert(0, str(args.repo))
    from vllm import SamplingParams
    from vllm.reasoning import ReasoningParserManager
    from src.user_simulation import build_llm, _str_to_bool
    from src.evaluation import parse_final_answers

    df = pd.read_csv(args.input_csv)
    sub = select_pairs(df, args.per_study, args.seed)
    assert len(sub) == 2 * args.per_study * sub.domain.nunique(), len(sub)
    assert sub.groupby("domain").uuid.nunique().eq(args.per_study).all()
    assert sub.groupby("prompt_type").size().eq(5 * args.per_study).all(), sub.groupby("prompt_type").size().to_dict()

    thinking = _str_to_bool(args.enable_thinking)
    llm_args = Namespace(
        model=args.model, tensor_parallel_size=args.tensor_parallel_size,
        gpu_memory_utilization=args.gpu_memory_utilization, reasoning_parser="qwen3",
        trust_remote_code=False, max_num_seqs=args.max_num_seqs,
        enable_expert_parallel=None, max_model_len=args.max_model_len,
        kv_cache_dtype="fp8", quantization=None, dtype="auto", attention_backend=None,
    )

    t_load = time.time()
    llm = build_llm(llm_args)
    load_s = time.time() - t_load

    sp = SamplingParams(temperature=args.temperature, top_k=args.top_k, top_p=args.top_p,
                        max_tokens=args.max_tokens, presence_penalty=0.0, frequency_penalty=0.0,
                        seed=args.seed, skip_special_tokens=False)
    rp_cls = ReasoningParserManager.get_reasoning_parser("qwen3")
    rp = rp_cls(tokenizer=llm.get_tokenizer(), chat_kwargs={"enable_thinking": thinking})

    prompts = sub.llm_prompt.astype(str).tolist()
    messages = [[{"role": "user", "content": p}] for p in prompts]

    t0 = time.time()
    outs = llm.chat(messages=messages, sampling_params=sp, use_tqdm=False,
                    chat_template_kwargs={"enable_thinking": thinking, "reasoning_effort": "medium"})
    wall = time.time() - t0

    recs = []
    for (_, row), out in zip(sub.iterrows(), outs):
        comp = out.outputs[0] if out.outputs else None
        text = (getattr(comp, "text", "") or "") if comp else ""
        _, final = rp.extract_reasoning(text, request=None)
        final = final or ""
        parsed = parse_final_answers(final)
        recs.append(dict(
            uuid=row.uuid, domain=row.domain, prompt_type=row.prompt_type,
            finish_reason=getattr(comp, "finish_reason", None) if comp else None,
            prompt_tokens=len(out.prompt_token_ids or []) if hasattr(out, "prompt_token_ids") else None,
            completion_tokens=len(comp.token_ids) if comp and getattr(comp, "token_ids", None) else None,
            final_answer=final,
            json_valid=int(_json_valid(final)),
            n_keys=len([k for k in parsed if str(k).startswith("Q")]),
            empty=int(not final.strip()),
        ))
    res = pd.DataFrame(recs)
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    res.to_csv(args.out_csv, index=False)

    comp_tokens = int(res.completion_tokens.fillna(0).sum())
    prompt_tokens = int(pd.Series([r["prompt_tokens"] for r in recs]).fillna(0).sum())
    proj_s = wall * (2000 / len(res))          # scale by prompt count, same batch shape
    summary = dict(
        n_prompts=len(res), wall_s=round(wall, 1), load_s=round(load_s, 1),
        completion_tokens=comp_tokens, prompt_tokens=prompt_tokens,
        gen_tokens_per_s=round(comp_tokens / wall, 1) if wall else None,
        truncated=int((res.finish_reason == "length").sum()),
        json_valid_pct=round(100 * res.json_valid.mean(), 1),
        empty_answers=int(res.empty.sum()),
        projected_full_run_min=round(proj_s / 60, 1),
        projected_full_run_cost_usd=round(proj_s / 3600 * A100_HOURLY, 2),
        projected_plus_load_cost_usd=round((proj_s + load_s) / 3600 * A100_HOURLY, 2),
    )
    print(json.dumps(summary, indent=2))
    print("\nper study x arm:")
    print(res.groupby(["domain", "prompt_type"]).agg(
        n=("uuid", "size"), json_valid=("json_valid", "mean"),
        mean_keys=("n_keys", "mean"), truncated=("finish_reason", lambda s: int((s == "length").sum()))
    ).round(2).to_string())


def _json_valid(text: str) -> bool:
    import json as _j
    try:
        _j.loads(text.strip())
        return True
    except Exception:
        return False


if __name__ == "__main__":
    main()
