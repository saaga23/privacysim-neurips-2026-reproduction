"""Stratified smoke test for the PrivacySIM reproduction (G3, R-5/R-6 redesign).

100-200 prompts: `per-study` participants x 5 studies x both arms, sampled
deterministically (pandas .sample(random_state=seed) over the sorted both-arm
uuid set per study). It runs under the AUTHORS' FULL-RUN configuration
(thinking on, reasoning_effort medium, max_tokens = max_model_len = 32,768,
temperature 1.0, top_p 0.95, top_k 20, presence_penalty 0.0, fp8 KV cache,
qwen3 parser, batch 256) and reuses the authors' own vLLM construction
(`src/user_simulation.build_llm`) — an operational validation, NOT a
scientific result:

  * finish_reason, prompt/completion token counts, wall-clock per batch,
    GPU memory and nvidia-smi utilization sampling;
  * length quantiles (p50/p90/p99/max) overall, per study and per arm;
  * JSON validity, empty answers, unmapped and missing model answers via the
    authors' scorer mapping path (plumbing only);
  * the authors' `evaluation.py` is executed on the smoke output for plumbing
    validation - accuracy is NOT printed or published (no optional stopping).

    python smoke50.py --repo /work/PrivacySIM --input-csv data/prompts_2types.csv \
        --out-csv /work/logs/runs/<run_id>/smoke_outputs.csv
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
import time
from argparse import Namespace
from pathlib import Path

import pandas as pd

NONE = "none"
EUAU = "previous_experiences+privacy_attitudes"
A100_80GB_HOURLY = 2.689  # VERIFIED 2026-12-02 from modal.com/pricing ($0.000747/s)


def _agg(vals: list) -> dict:
    if not vals:
        return {}
    s = sorted(float(v) for v in vals)
    return {"n": len(s), "mean": round(sum(s) / len(s), 1),
            "p50": s[len(s) // 2],
            "p90": s[min(len(s) - 1, int(0.9 * (len(s) - 1)))],
            "p99": s[min(len(s) - 1, int(0.99 * (len(s) - 1)))],
            "max": s[-1]}


class _GpuSampler(threading.Thread):
    def __init__(self, interval: float = 5.0):
        super().__init__(daemon=True)
        self.interval = interval
        self.stop_flag = threading.Event()
        self.util, self.mem = [], []

    def run(self):
        while not self.stop_flag.wait(self.interval):
            try:
                out = subprocess.run(
                    ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used",
                     "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=10).stdout.strip().splitlines()[0]
                u, m = [int(x) for x in out.split(",")]
                self.util.append(u)
                self.mem.append(m)
            except Exception:
                continue

    def summary(self) -> dict:
        if not self.util:
            return {"samples": 0}
        return {"samples": len(self.util),
                "util_avg_pct": round(sum(self.util) / len(self.util), 1),
                "util_max_pct": max(self.util),
                "mem_used_max_mib": max(self.mem)}


def select_pairs(df: pd.DataFrame, per_study: int, seed: int) -> pd.DataFrame:
    """Deterministic: per study, `per_study` uuids present in BOTH arms."""
    picked = []
    for domain, g in df.groupby(df["domain"].astype(str).str.strip().str.lower()):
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
    ap.add_argument("--out-csv", type=Path, default=Path("/work/logs/runs/smoke/smoke_outputs.csv"))
    ap.add_argument("--model", default="Qwen/Qwen3.5-27B")
    ap.add_argument("--per-study", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--top-k", type=int, default=20)
    ap.add_argument("--presence-penalty", type=float, default=0.0)
    ap.add_argument("--frequency-penalty", type=float, default=0.0)
    ap.add_argument("--max-model-len", type=int, default=32768)
    ap.add_argument("--max-num-seqs", type=int, default=256)
    ap.add_argument("--gpu-memory-utilization", type=float, default=0.88)
    ap.add_argument("--tensor-parallel-size", type=int, default=1)
    ap.add_argument("--batch-size", type=int, default=256)
    ap.add_argument("--kv-cache-dtype", default="fp8")
    ap.add_argument("--reasoning-parser", default="qwen3")
    ap.add_argument("--reasoning-effort", default="medium")
    ap.add_argument("--enable-thinking", default="true")
    args = ap.parse_args()

    sys.path.insert(0, str(args.repo))
    from vllm import SamplingParams
    from vllm.reasoning import ReasoningParserManager
    from src.user_simulation import build_llm, _str_to_bool
    from src.evaluation import parse_final_answers, is_q_key, map_value, parse_user_responses

    df = pd.read_csv(args.input_csv)
    sub = select_pairs(df, args.per_study, args.seed)
    assert len(sub) == 2 * args.per_study * sub["domain"].str.strip().str.lower().nunique(), len(sub)
    assert sub.groupby("domain").uuid.nunique().eq(args.per_study).all()
    assert sub.groupby("prompt_type").size().eq(args.per_study * sub["domain"].str.strip().str.lower().nunique()).all()

    thinking = _str_to_bool(args.enable_thinking)
    llm_args = Namespace(
        model=args.model, tensor_parallel_size=args.tensor_parallel_size,
        gpu_memory_utilization=args.gpu_memory_utilization,
        reasoning_parser=args.reasoning_parser,
        trust_remote_code=False, max_num_seqs=args.max_num_seqs,
        enable_expert_parallel=None, max_model_len=args.max_model_len,
        kv_cache_dtype=args.kv_cache_dtype, quantization=None, dtype="auto",
        attention_backend=None,
    )

    import torch
    t_load = time.time()
    llm = build_llm(llm_args)
    load_s = round(time.time() - t_load, 1)

    sp = SamplingParams(temperature=args.temperature, top_k=args.top_k, top_p=args.top_p,
                        max_tokens=args.max_tokens, presence_penalty=args.presence_penalty,
                        frequency_penalty=args.frequency_penalty, seed=args.seed,
                        skip_special_tokens=False)
    rp_cls = ReasoningParserManager.get_reasoning_parser(args.reasoning_parser)
    rp = rp_cls(tokenizer=llm.get_tokenizer(), chat_kwargs={"enable_thinking": thinking})

    sampler = _GpuSampler()
    batch_size = args.batch_size
    recs = []
    batch_times = []
    sampler.start()
    t0 = time.time()
    n_batches = (len(sub) + batch_size - 1) // batch_size
    for bi, start in enumerate(range(0, len(sub), batch_size)):
        chunk = sub.iloc[start:start + batch_size]
        t_b = time.time()
        messages = [[{"role": "user", "content": str(p).strip()}] for p in chunk.llm_prompt]
        outs = llm.chat(messages=messages, sampling_params=sp, use_tqdm=False,
                        chat_template_kwargs={"enable_thinking": thinking,
                                              "reasoning_effort": args.reasoning_effort})
        for (_, row), out in zip(chunk.iterrows(), outs):
            comp = out.outputs[0] if out.outputs else None
            text = (getattr(comp, "text", "") or "") if comp is not None else ""
            _, final = rp.extract_reasoning(text, request=None)
            final = final or ""
            try:
                parsed = parse_final_answers(final)
            except Exception:
                parsed = {}
            gt = {k: v for k, v in parse_user_responses(str(row.get("responses", ""))).items()
                  if is_q_key(k)}
            n_mappable = sum(1 for v in gt.values() if map_value(str(row["domain"]), v) is not None)
            recs.append(dict(
                uuid=row.uuid, domain=row.domain, prompt_type=row.prompt_type,
                finish_reason=getattr(comp, "finish_reason", None) if comp is not None else None,
                prompt_tokens=len(out.prompt_token_ids or []) if hasattr(out, "prompt_token_ids") else 0,
                completion_tokens=len(comp.token_ids) if comp is not None and getattr(comp, "token_ids", None) else 0,
                final_answer=final,
                json_valid=int(_json_valid(final)),
                n_keys=len([k for k in parsed if str(k).startswith("Q")]),
                n_gt_mappable=n_mappable,
                model_missing=sum(1 for k in gt if k not in parsed),
                model_unmapped=sum(1 for k, v in gt.items()
                                   if k in parsed and map_value(str(row["domain"]), parsed[k]) is None),
                empty=int(not final.strip()),
            ))
        batch_times.append(round(time.time() - t_b, 1))
        res_now = pd.DataFrame(recs)
        args.out_csv.parent.mkdir(parents=True, exist_ok=True)
        res_now.to_csv(args.out_csv, index=False)  # checkpoint after each batch
        print(f"batch {bi + 1}/{n_batches} done in {batch_times[-1]}s", flush=True)
    wall = time.time() - t0
    sampler.stop_flag.set()

    res = pd.DataFrame(recs)
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    res.to_csv(args.out_csv, index=False)

    gen_s = max(wall - load_s, 0.1)
    comp_tokens = int(res.completion_tokens.fillna(0).sum())
    prompt_tokens = int(res.prompt_tokens.fillna(0).sum())
    proj_s = (wall - load_s) * (2000 / len(res)) + 2 * load_s  # full run: 5x generation + 2 loads
    summary = dict(
        n_prompts=len(res), wall_s=round(wall, 1), load_s=load_s,
        batch_wall_s=batch_times, batches=n_batches,
        completion_tokens=comp_tokens, prompt_tokens=prompt_tokens,
        gen_tokens_per_s=round(comp_tokens / gen_s, 1),
        completion_len=_agg(res.completion_tokens.fillna(0).tolist()),
        completion_by_arm={str(k): _agg(v.tolist()) for k, v in res.groupby("prompt_type").completion_tokens},
        completion_by_study={str(k): _agg(v.tolist()) for k, v in res.groupby("domain").completion_tokens},
        truncated=int((res.finish_reason == "length").sum()),
        empty_answers=int(res.empty.sum()),
        model_missing=int(res.model_missing.sum()), model_unmapped=int(res.model_unmapped.sum()),
        json_valid_pct=round(100 * res.json_valid.mean(), 1),
        gpu=_gpu_meta(), gpu_sampler=sampler.summary(),
        torch_max_memory_gib=round(torch.cuda.max_memory_allocated() / 2**30, 2),
        # projection uses MEASURED decode time scaled by prompt count + 2 engine loads
        projected_full_run_min=round(proj_s / 60, 1),
        projected_full_run_cost_usd=round(proj_s / 3600 * A100_80GB_HOURLY, 2),
        projected_full_run_cost_1p5x_usd=round(proj_s / 3600 * A100_80GB_HOURLY * 1.5, 2),
        pricing_note=f"A100-80GB ${A100_80GB_HOURLY}/h verified from modal.com/pricing 2026-12-02",
        note="operational metrics only - accuracy and gain intentionally NOT computed (R-6)",
    )
    print(json.dumps(summary, indent=2, default=str))
    print("\nper study x arm:")
    print(res.groupby(["domain", "prompt_type"]).agg(
        n=("uuid", "size"), json_valid=("json_valid", "mean"),
        mean_keys=("n_keys", "mean"), truncated=("finish_reason", lambda s: int((s == "length").sum()))
    ).round(2).to_string())

    # authors' scorer plumbing on the smoke output - do NOT print accuracy (R-6)
    try:
        merged = sub.copy()
        key = res.set_index(["uuid", "prompt_type"])
        merged["final_answer"] = [key.loc[(r.uuid, r.prompt_type), "final_answer"]
                                  for _, r in merged.iterrows()]
        merged["model_thoughts"] = ""
        plumb_csv = args.out_csv.parent / "smoke_for_eval.csv"
        merged.to_csv(plumb_csv, index=False)
        r = subprocess.run(
            [sys.executable, "src/evaluation.py", "--input-csv", str(plumb_csv),
             "--summary-csv", str(args.out_csv.parent / "smoke_eval_summary.csv")],
            cwd=str(args.repo), capture_output=True, text=True)
        print("evaluation.py plumbing:", "OK" if r.returncode == 0 else f"FAILED (exit {r.returncode})")
        if r.returncode != 0:
            print(r.stderr[-500:])
    except Exception as e:
        print("evaluation.py plumbing could not run:", repr(e)[:200])


def _gpu_meta() -> dict:
    import torch
    meta = {"gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
            "cuda_version": torch.version.cuda, "torch_version": torch.__version__}
    for mod in ("vllm", "transformers", "flashinfer"):
        try:
            m = __import__(mod)
            meta[f"{mod}_version"] = getattr(m, "__version__", "unknown")
        except Exception:
            meta[f"{mod}_version"] = "IMPORT FAILED"
    return meta


def _json_valid(text: str) -> bool:
    import json as _j
    try:
        _j.loads(text.strip())
        return True
    except Exception:
        return False


if __name__ == "__main__":
    main()
