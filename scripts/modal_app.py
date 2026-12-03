"""Modal execution path for the PrivacySIM reproduction.

G3 pre-smoke corrections (Lor review; user-approved 2026-12-02):

- P0-1  primary inference configuration = the authors' thinking configuration:
        enable_thinking=true, reasoning_effort=medium, max_tokens=32768,
        max_model_len=32768, temperature=1.0, top_p=0.95, top_k=20,
        presence_penalty=0.0, frequency_penalty=0.0, kv_cache_dtype=fp8,
        reasoning_parser=qwen3, batch_size=256, max_num_seqs=256,
        gpu_memory_utilization=0.88. TP=1 on 1x A100-80GB is the declared
        hardware deviation (authors: TP=8 on 8x A100-40GB).
- M-4   model revision pinned (Qwen/Qwen3.5-27B @ 81a287ca...); snapshotted by
        the CPU prep stage into the HF-cache volume at a path containing
        "qwen3.5" so the authors' build_llm applies the Qwen engine kwargs.
- M-5   environment from the authors' requirements.lock on Python 3.10
        (+cu128 torch index), plus `datasets` (the lock omits it).
- P0-5  all outputs land on the persistent work volume under
        /logs/runs/<run_id>/; the volume is mounted at ONE path (/logs); the
        HF cache keeps its own volume (/hf). Checkpoint = the authors'
        per-batch CSV write + a progress manifest; committed after each batch.
- R-4   harness scripts are fetched at a pinned HF revision and verified by
        sha256 against the pinned metadata/source_manifest.json copy in the
        image before any run.
- P0-4  run orchestration supports seeds 42/43/44 as separate runs with unique
        run IDs; slice-level resume for the full run.
- CPU   data preparation (dataset download, prompt build, stratified sample,
        model snapshot download + weight hashing) runs in a CPU stage; GPU
        functions only load the model and generate (Part 3 section 9).

Privacy: raw outputs (persona text, responses, model_thoughts) stay on the
private volume; only aggregate metrics and safe metadata leave the run
directory. Trackio receives aggregates only.

Usage:
    modal run modal_app.py --stage prep --seed 42     # CPU: provenance, dataset, prompts, sample, model snapshot
    modal run modal_app.py --stage smoke --seed 42    # GPU: bounded stratified smoke (200 prompts, G3)
    modal run modal_app.py --stage full --seed 42     # GPU: one seeded run (requires separate G4 approval)
    modal run modal_app.py --stage evaluate --run-id R  # CPU: authors' scorer + our analysis

Notes:
- `bash -n` could not be used on this machine (no WSL distro); the driver's
  heredoc blocks are compile-checked instead.
- The smoke's generation loop is our instrumented copy of the authors'
  run_inference (identical engine construction via the authors' build_llm,
  identical SamplingParams / chat_template_kwargs / batching / parser calls)
  with finish reasons and token counts captured. The authors' script itself is
  executed unmodified end-to-end on one prompt (author_probe) to prove the
  author path works in this environment. Declared as D-014.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import modal

REPO = "/opt/PrivacySIM"
SCRIPTS = "/opt/repro"
LOGS = "/logs"          # single canonical mount of the work volume (P0-5)
CACHE = "/hf"           # HF cache volume (separate volume)
SHA = "2429c8a1b98d392cb0539ab0dbb49621112c2c74"
DATASET_REVISION = "5de159f00bfac2ca2e7f4a50698ead7baf16d6bd"
MODEL_REPO = "Qwen/Qwen3.5-27B"
MODEL_REVISION = "81a287ca484a5e71148f5beb7f367bb5286d70f9"
MODEL_SNAPSHOT_DIR = "/hf/models/qwen3.5-27b@81a287c"  # contains "qwen3.5" (M-4 trap)
HARNESS_REVISION = "011f5fa4ec819f44babc9d456f0592a0add87e8e"  # R-4: blob-hash manifest revision

SMOKE_PARTICIPANTS_PER_STUDY = 20
SMOKE_ARMS = ["none", "previous_experiences+privacy_attitudes"]
FULL_SEEDS = [42, 43, 44]  # P0-4 (used by the full-run orchestration, G4)

# The authors' thinking configuration as CLI flags (P0-1). Used verbatim by the
# author-script probe and the full-run slices; the instrumented smoke loop uses
# the equivalent kwargs directly.
PRIMARY_FLAGS = [
    "--enable-thinking", "true",
    "--reasoning-effort", "medium",
    "--max-tokens", "32768",
    "--max-model-len", "32768",
    "--temperature", "1.0",
    "--top-p", "0.95",
    "--top-k", "20",
    "--presence-penalty", "0.0",
    "--frequency-penalty", "0.0",
    "--kv-cache-dtype", "fp8",
    "--reasoning-parser", "qwen3",
    "--gpu-memory-utilization", "0.88",
    "--max-num-seqs", "256",
    "--batch-size", "256",
    "--tensor-parallel-size", "1",   # declared deviation: 1x A100-80GB vs 8x A100-40GB
]

ENGINE_KWARGS = {
    "model": MODEL_SNAPSHOT_DIR,
    "tensor_parallel_size": 1,
    "gpu_memory_utilization": 0.88,
    "reasoning_parser": "qwen3",
    "trust_remote_code": False,
    "enable_chunked_prefill": True,
    "max_num_batched_tokens": 2048,
    "enable_prefix_caching": True,
    "max_num_seqs": 256,
    "max_model_len": 32768,
    "kv_cache_dtype": "fp8",
    "mamba_cache_mode": "align",
    "mamba_block_size": 8,
    "language_model_only": True,
    "attention_backend": "flashinfer",
    "performance_mode": "interactivity",
}


def _clone_and_checkout() -> str:
    return (
        f"git clone https://github.com/james-flemings/PrivacySIM {REPO} && "
        f"cd {REPO} && git checkout {SHA}"
    )


data_image = (
    modal.Image.debian_slim(python_version="3.10")
    .apt_install("git", "git-lfs")
    .pip_install("pandas", "datasets", "huggingface-hub==1.13.0")
    .run_commands(_clone_and_checkout())
    .run_commands(
        # harness scripts at the pinned revision (R-4) - both images carry them
        # so _verify_harness works everywhere; sha256-verified at runtime
        f"mkdir -p {SCRIPTS} && python -c \"from huggingface_hub import hf_hub_download as d; "
        f"[d('saaga/privacysim-repro', f, repo_type='dataset', revision='{HARNESS_REVISION}', "
        f"local_dir='{SCRIPTS}') for f in "
        f"['audit_manifest.py','analyze.py','smoke50.py','privacysim_run.sh','modal_app.py',"
        f"'RUNS.md','metadata/source_manifest.json']]\"",
    )
)

# FlashInfer JIT-compiles kernels at engine init and needs nvcc + CUDA headers
# in the container; a slim base lacks them (observed 2026-12-02: "Could not find
# nvcc"). The authors' config mandates attention_backend=flashinfer, so the GPU
# image is built on a CUDA 12.8 devel base.
cuda_base = modal.Image.from_registry(
    "nvidia/cuda:12.8.1-devel-ubuntu22.04", add_python="3.10"
)

image = (
    cuda_base
    .apt_install("git", "git-lfs")
    .run_commands(
        _clone_and_checkout(),
        # torch cu128 stack first so the lock's torch pins resolve against it
        "pip install --no-cache-dir torch==2.10.0+cu128 torchaudio==2.10.0+cu128 "
        "torchvision==0.25.0+cu128 --index-url https://download.pytorch.org/whl/cu128",
        # the authors' requirements.lock has a prose header line pip rejects:
        # "Using Python 3.10.12 environment at: .venv-review" — keep only
        # pinned-spec lines (pip freeze format is name==version; the prose line
        # carries no '==') (review M-5 fidelity note, recorded in the log).
        # Install with --no-deps: the lock is a full pip freeze of the authors'
        # working env, and joint resolution FAILS because compressed-tensors
        # 0.14.0.1 declares transformers<5.0.0 while the freeze pins 5.6.2
        # (observed in build logs 2026-12-02). A freeze reinstall with --no-deps
        # reproduces the authors' env exactly, including their inconsistent pair.
        f"grep -E '==' {REPO}/requirements.lock > /tmp/req.lock && "
        "pip install --no-cache-dir --no-deps -r /tmp/req.lock",
        # the lock omits datasets (review M-5) and its resolver deps pyarrow/
        # multiprocess/xxhash; install without deps to avoid disturbing the
        # pinned env, then assert the imports the prep stage needs
        "pip install --no-cache-dir --no-deps datasets==5.0.1 pyarrow==25.0.1 "
        "multiprocess==0.70.19 xxhash==4.1.0 dill==0.4.1",
        "python -c \"import datasets, pandas, pyarrow, vllm, flashinfer; "
        "print('env imports OK:', datasets.__version__, pandas.__version__)\"",
        # harness scripts at the pinned revision (R-4), sha256-verified at runtime
        f"mkdir -p {SCRIPTS} && python -c \"from huggingface_hub import hf_hub_download as d; "
        f"[d('saaga/privacysim-repro', f, repo_type='dataset', revision='{HARNESS_REVISION}', "
        f"local_dir='{SCRIPTS}') for f in "
        f"['audit_manifest.py','analyze.py','smoke50.py','privacysim_run.sh','modal_app.py',"
        f"'RUNS.md','metadata/source_manifest.json']]\"",
    )
)

app = modal.App("privacysim-repro", image=image)

vol = modal.Volume.from_name("privacysim-work", create_if_missing=True)
hf_cache = modal.Volume.from_name("privacysim-hf-cache", create_if_missing=True)
work_volumes = {LOGS: vol}
all_volumes = {LOGS: vol, CACHE: hf_cache}


def _utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _verify_harness() -> dict:
    """R-4: assert the image's harness scripts match the sha256 values in the
    pinned metadata/source_manifest.json copy inside the image."""
    manifest_path = Path(SCRIPTS) / "metadata" / "source_manifest.json"
    if not manifest_path.exists():
        raise SystemExit("R-4: pinned source_manifest.json missing from the image")
    pinned = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = pinned.get("implementation_files", {}).get("sha256", {})
    result, mismatches = {}, []
    for name, expected_hash in expected.items():
        p = Path(SCRIPTS) / name
        actual = _sha256(p) if p.exists() else "MISSING"
        result[name] = actual
        if actual != expected_hash:
            mismatches.append(f"{name}: {actual[:12]} != {expected_hash[:12]}")
    if mismatches:
        raise SystemExit(f"HARNESS SHA MISMATCH (R-4): {mismatches}")
    return result


def _run(cmd: list[str], env: dict | None = None, cwd: str = REPO) -> None:
    e = dict(os.environ, HF_HOME=CACHE, TOKENIZERS_PARALLELISM="false")
    e.update(env or {})
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=cwd, env=e)


def _stage_data() -> None:
    """Pinned dataset -> authors' prompt builder -> two-arm CSV."""
    _run([
        "python", "-c",
        "from datasets import load_dataset;"
        "load_dataset('jamesflemings/PrivacySIM','sampled',split='train',"
        f"revision='{DATASET_REVISION}')"
        f".to_csv('{REPO}/data/dataset.csv', index=False)",
    ])
    _run(["python", "scripts/process_datasets.py", "--stage", "prompts"])
    _run([
        "python", "-c",
        "import pandas as pd;"
        f"d=pd.read_csv('{REPO}/data/dataset_with_prompts.csv');"
        "k=['none','previous_experiences+privacy_attitudes'];"
        "d=d[d.prompt_type.isin(k)].sort_values(['uuid','prompt_type']);"
        "assert len(d)==2000, len(d);"
        f"d.to_csv('{REPO}/data/prompts_2types.csv', index=False);print(len(d))",
    ])


def _stratified_sample(prompts_csv: str, participants: int, seed: int):
    """Deterministic stratified sample: `participants` uuids per study, both
    arms, RNG seeded per review R-5. Returns (row indices, private manifest).
    The (uuid, arm) manifest is written to the PRIVATE run directory only."""
    import random
    import pandas as pd
    df = pd.read_csv(prompts_csv).reset_index(drop=True)
    df["domain_norm"] = df["domain"].astype(str).str.strip().str.lower()
    rng = random.Random(seed)
    chosen = {}
    for dom in sorted(df["domain_norm"].unique()):
        sub = df[df["domain_norm"] == dom]
        uuids = sorted(sub["uuid"].astype(str).unique())
        if len(uuids) < participants:
            raise SystemExit(f"study {dom}: only {len(uuids)} participants, need {participants}")
        chosen[dom] = sorted(rng.sample(uuids, participants))
    rows, manifest = [], []
    for dom in sorted(chosen):
        for u in chosen[dom]:
            for arm in SMOKE_ARMS:
                m = df[(df["domain_norm"] == dom) & (df["uuid"].astype(str) == u)
                       & (df["prompt_type"] == arm)]
                assert len(m) == 1, (dom, u, arm, len(m))
                r = int(m.index[0])
                rows.append(r)
                manifest.append({"row": r, "domain": dom, "uuid": u, "prompt_type": arm})
    return rows, manifest


@app.function(image=data_image, volumes=all_volumes, timeout=3600, cpu=8.0, memory=32768)
def prep(seed: int = 42, run_id: str = "") -> str:
    """CPU stage: provenance, pinned dataset, authors' prompts, stratified
    sample, model snapshot + weight hashes. No GPU time spent here."""
    run_id = run_id or f"run-{_utcnow()[:10].replace('-', '')}-smk{seed}"
    run_dir = Path(LOGS) / "runs" / run_id
    if run_dir.exists():
        if (run_dir / "run_meta.json").exists():
            raise SystemExit(f"run dir {run_dir} already exists and is complete - refusing to overwrite (P0-5)")
        import shutil
        shutil.rmtree(run_dir)
        print(f"removed incomplete run dir from a failed prep: {run_dir}")
    run_dir.mkdir(parents=True, exist_ok=True)

    harness = _verify_harness()
    meta: dict = {
        "run_id": run_id, "seed": seed, "stage": "prep",
        "started_utc": _utcnow(),
        "model_repo": MODEL_REPO, "model_revision": MODEL_REVISION,
        "dataset_revision": DATASET_REVISION, "author_code_commit": SHA,
        "harness_revision": HARNESS_REVISION, "harness_sha256_verified": harness,
        "gpu_planned": "A100-80GB (TP=1, declared deviation)",
        "primary_config": {
            "enable_thinking": True, "reasoning_effort": "medium",
            "max_tokens": 32768, "max_model_len": 32768, "temperature": 1.0,
            "top_p": 0.95, "top_k": 20, "presence_penalty": 0.0,
            "frequency_penalty": 0.0, "kv_cache_dtype": "fp8",
            "reasoning_parser": "qwen3", "batch_size": 256, "max_num_seqs": 256,
            "gpu_memory_utilization": 0.88, "tensor_parallel_size": 1,
        },
    }

    freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True)
    (run_dir / "pip_freeze.txt").write_text(freeze.stdout, encoding="utf-8")
    meta["python_version"] = sys.version.split()[0]
    import pandas as pd_mod
    meta["pandas_version"] = pd_mod.__version__
    import datasets as ds_pkg
    meta["datasets_version"] = ds_pkg.__version__
    try:
        import huggingface_hub as hh
        meta["huggingface_hub_version"] = hh.__version__
    except Exception:
        pass

    t0 = time.time()
    _stage_data()
    meta["data_stage_seconds"] = round(time.time() - t0, 1)

    prompts_csv = Path(REPO) / "data" / "prompts_2types.csv"
    rows, manifest = _stratified_sample(str(prompts_csv), SMOKE_PARTICIPANTS_PER_STUDY, seed)
    (run_dir / "sample_rows.txt").write_text("\n".join(str(r) for r in rows) + "\n", encoding="utf-8")
    # PRIVATE: uuids are participant identifiers - volume only, never published
    (run_dir / "sampling_manifest_private.json").write_text(json.dumps({
        "algorithm": "sorted-uuid per study, random.Random(seed).sample, both arms, row order preserved",
        "seed": seed, "participants_per_study": SMOKE_PARTICIPANTS_PER_STUDY,
        "total_prompts": len(rows), "manifest": manifest,
    }, indent=1), encoding="utf-8")
    per_study = {}
    for m in manifest:
        per_study[m["domain"]] = per_study.get(m["domain"], 0) + 1
    (run_dir / "sampling_summary_public.json").write_text(json.dumps({
        "algorithm": "sorted-uuid per study, random.Random(seed).sample, both arms",
        "seed": seed, "participants_per_study": SMOKE_PARTICIPANTS_PER_STUDY,
        "total_prompts": len(rows),
        "prompts_per_study": per_study,
        "private_manifest_sha256": _sha256(run_dir / "sampling_manifest_private.json"),
    }, indent=1), encoding="utf-8")

    (run_dir / "inputs").mkdir(exist_ok=True)
    (run_dir / "inputs" / "prompts_2types.csv").write_bytes(prompts_csv.read_bytes())
    meta["prompts_2types_sha256"] = _sha256(prompts_csv)

    from huggingface_hub import snapshot_download
    t1 = time.time()
    snap = snapshot_download(MODEL_REPO, revision=MODEL_REVISION, local_dir=MODEL_SNAPSHOT_DIR)
    meta["model_snapshot_seconds"] = round(time.time() - t1, 1)
    meta["model_snapshot_path"] = str(snap)
    weights = {}
    for p in sorted(Path(snap).glob("*.safetensors")):
        weights[p.name] = _sha256(p)  # ~54 GB hashed once, CPU stage
    (run_dir / "model_files_sha256.json").write_text(json.dumps(weights, indent=1), encoding="utf-8")
    meta["weight_files_hashed"] = len(weights)
    cfg = Path(snap) / "config.json"
    meta["model_config_sha256"] = _sha256(cfg) if cfg.exists() else None
    meta["tokenizer_files"] = [p.name for p in Path(snap).iterdir()
                               if p.name.startswith("tokenizer") or p.name.endswith("token.json")]

    meta["finished_utc"] = _utcnow()
    (run_dir / "run_meta.json").write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")
    vol.commit()
    print("PREP COMPLETE:", run_id)
    return run_id


class _GpuSampler(threading.Thread):
    """Samples nvidia-smi utilization/memory during generation."""

    def __init__(self, interval: float = 5.0):
        super().__init__(daemon=True)
        self.interval = interval
        self.stop_flag = threading.Event()
        self.util: list[int] = []
        self.mem: list[int] = []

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


def _instrumented_generation(run_dir: Path, seed: int, rows: list[int]) -> dict:
    """Smoke engine: the authors' build_llm + identical SamplingParams,
    chat_template_kwargs, batching (256), parser extraction and per-batch CSV
    checkpointing - with finish reasons and token counts captured."""
    import random
    sys.path.insert(0, f"{REPO}/src")
    import torch
    import pandas as pd
    import user_simulation as usim  # authors' module, unmodified

    run_id = run_dir.name
    out_csv = run_dir / "outputs.csv"
    done_path = run_dir / "progress.json"
    done = json.loads(done_path.read_text()) if done_path.exists() else {"rows": []}

    prompts_full = pd.read_csv(run_dir / "inputs" / "prompts_2types.csv")
    sample = prompts_full.iloc[rows].reset_index(drop=False).rename(columns={"index": "_orig_row"})
    sample["model_thoughts"] = ""
    sample["final_answer"] = ""
    local_of = {int(orig): int(loc) for loc, orig in zip(sample.index, sample["_orig_row"])}

    args_ns = SimpleNamespace(
        model=MODEL_SNAPSHOT_DIR, tensor_parallel_size=1, gpu_memory_utilization=0.88,
        reasoning_parser="qwen3", trust_remote_code=False, enable_expert_parallel=None,
        max_model_len=32768, kv_cache_dtype="fp8", quantization=None, dtype="auto",
        attention_backend=None, max_num_seqs=256,
    )
    t_load = time.time()
    llm = usim.build_llm(args_ns)  # the authors' engine construction, unmodified
    load_seconds = round(time.time() - t_load, 1)

    from vllm.reasoning import ReasoningParserManager  # mirrors authors' import
    parser_cls = ReasoningParserManager.get_reasoning_parser("qwen3")
    reasoning_parser = parser_cls(tokenizer=llm.get_tokenizer(),
                                  chat_kwargs={"enable_thinking": True})

    from vllm import SamplingParams
    sampling = SamplingParams(temperature=1.0, top_k=20, top_p=0.95, max_tokens=32768,
                              presence_penalty=0.0, frequency_penalty=0.0, seed=seed,
                              skip_special_tokens=False)

    batch_size = 256  # authors' default
    todo = [loc for orig, loc in local_of.items() if orig not in set(done["rows"])]

    sampler = _GpuSampler()
    batch_times: list[float] = []
    metrics_rows: list[dict] = []
    t_start = time.time()
    sampler.start()
    n_batches = (len(todo) + batch_size - 1) // batch_size if todo else 0
    for bi, start in enumerate(range(0, len(todo), batch_size)):
        batch_locals = todo[start:start + batch_size]
        t_b = time.time()
        messages = [[{"role": "user", "content": str(row["llm_prompt"]).strip()}]
                    for _, row in sample.loc[batch_locals].iterrows()]
        outputs = llm.chat(messages=messages, sampling_params=sampling, use_tqdm=False,
                           chat_template_kwargs={"enable_thinking": True,
                                                 "reasoning_effort": "medium"})
        for local, out in zip(batch_locals, outputs):
            comp = out.outputs[0] if out.outputs else None
            raw_text = (getattr(comp, "text", "") or "") if comp is not None else ""
            reasoning, content = reasoning_parser.extract_reasoning(raw_text, request=None)
            sample_out_row = sample.loc[local]
            sample.at[local, "model_thoughts"] = reasoning or ""
            sample.at[local, "final_answer"] = content or ""
            metrics_rows.append({
                "row": int(sample_out_row["_orig_row"]),
                "uuid": str(sample_out_row["uuid"]),
                "domain": str(sample_out_row["domain"]).strip().lower(),
                "prompt_type": str(sample_out_row["prompt_type"]),
                "finish_reason": str(getattr(comp, "finish_reason", None)) if comp is not None else "none",
                "completion_tokens": int(len(getattr(comp, "token_ids", []) or [])) if comp is not None else 0,
                "prompt_tokens": int(len(getattr(out, "prompt_token_ids", []) or [])),
                "thought_chars": len(reasoning or ""),
                "answer_chars": len(content or ""),
                "local": local,
            })
            done["rows"].append(int(sample_out_row["_orig_row"]))
        batch_times.append(round(time.time() - t_b, 1))
        sample.to_csv(out_csv, index=False)  # the authors' checkpoint mechanism
        done["rows"] = sorted(set(done["rows"]))
        done_path.write_text(json.dumps(done, indent=1))
        vol.commit()
        print(f"batch {bi + 1}/{n_batches} done in {batch_times[-1]}s", flush=True)

    sampler.stop_flag.set()
    total_seconds = round(time.time() - t_start, 1)

    # scorer plumbing only - NO accuracy computed or published (R-6)
    sys.path.insert(0, REPO)
    from src.evaluation import parse_final_answers, is_q_key, map_value, parse_user_responses
    parse_ok = q_total = missing = unmapped = 0
    for m in metrics_rows:
        orig = m["row"]
        srow = sample.loc[m["local"]]
        gt = parse_user_responses(str(prompts_full.iloc[orig]["responses"]))
        try:
            mq = {k: v for k, v in parse_final_answers(str(srow["final_answer"])).items() if is_q_key(k)}
            parse_ok += 1
        except Exception:
            mq = {}
        q_total += len(mq)
        for k, v in {k: v for k, v in gt.items() if is_q_key(k)}.items():
            if k not in mq:
                missing += 1
            elif map_value(str(prompts_full.iloc[orig]["domain"]), v) is None:
                unmapped += 1
    plumbing = {"rows": len(metrics_rows), "json_parse_ok": parse_ok,
                "q_keys_total": q_total, "model_missing": missing,
                "model_unmapped": unmapped,
                "note": "scorer mapping/parsing path validated; no accuracy computed"}

    def agg(vals):
        if not vals:
            return {}
        s = sorted(vals)
        return {"n": len(s), "mean": round(sum(s) / len(s), 1), "p50": s[len(s) // 2],
                "p90": s[min(len(s) - 1, int(0.9 * (len(s) - 1)))],
                "p99": s[min(len(s) - 1, int(0.99 * (len(s) - 1)))], "max": s[-1]}

    by_arm, by_study = {}, {}
    for m in metrics_rows:
        by_arm.setdefault(m["prompt_type"], []).append(m["completion_tokens"])
        by_study.setdefault(m["domain"], []).append(m["completion_tokens"])

    summary = {
        "run_id": run_id, "stage": "smoke", "seed": seed,
        "gpu": _gpu_env_meta(), "engine_kwargs": ENGINE_KWARGS,
        "model_revision": MODEL_REVISION, "dataset_revision": DATASET_REVISION,
        "harness_revision": HARNESS_REVISION,
        "load_seconds": load_seconds, "total_seconds": total_seconds,
        "batch_wall_seconds": batch_times, "batches": len(batch_times),
        "tokens_per_second_decode": round(
            sum(m["completion_tokens"] for m in metrics_rows)
            / max(total_seconds, 1), 1),  # total_seconds already excludes load
        "completion_tokens": agg([m["completion_tokens"] for m in metrics_rows]),
        "prompt_tokens": agg([m["prompt_tokens"] for m in metrics_rows]),
        "completion_by_arm": {k: agg(v) for k, v in by_arm.items()},
        "completion_by_study": {k: agg(v) for k, v in by_study.items()},
        "finish_reasons": {k: sum(1 for m in metrics_rows if m["finish_reason"] == k)
                           for k in {m["finish_reason"] for m in metrics_rows}},
        "truncated": sum(1 for m in metrics_rows if m["finish_reason"] == "length"),
        "empty_final_answer": sum(1 for m in metrics_rows if m["answer_chars"] == 0),
        "gpu_sampler": sampler.summary(),
        "scorer_plumbing": plumbing,
        "note": "operational metrics only - accuracy and gain intentionally NOT computed (R-6)",
    }
    try:
        summary["torch_max_memory_gib"] = round(torch.cuda.max_memory_allocated() / 2**30, 2)
    except Exception:
        pass
    (run_dir / "smoke_metrics.json").write_text(
        json.dumps(summary, indent=1, default=str), encoding="utf-8")
    vol.commit()
    return summary


def _gpu_env_meta() -> dict:
    import torch
    meta = {
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "cuda_version": torch.version.cuda,
        "torch_version": torch.__version__,
    }
    for mod in ("vllm", "transformers", "flashinfer"):
        try:
            m = __import__(mod)
            meta[f"{mod}_version"] = getattr(m, "__version__", "unknown")
        except Exception:
            meta[f"{mod}_version"] = "IMPORT FAILED"
    return meta


@app.function(image=image, volumes=all_volumes, gpu="A100-80GB", timeout=3600)
def smoke(seed: int = 42, run_id: str = "") -> dict:
    """Bounded GPU smoke test (G3): 200 prompts, authors' thinking config.
    Operational metrics only; no accuracy, no gain, no full run."""
    run_id = run_id or f"run-{_utcnow()[:10].replace('-', '')}-smk{seed}"
    run_dir = Path(LOGS) / "runs" / run_id
    if not (run_dir / "sampling_manifest_private.json").exists():
        raise SystemExit(f"run {run_id} has no prep artifacts - run the prep stage first")
    _verify_harness()

    (Path(REPO) / "data").mkdir(parents=True, exist_ok=True)
    (Path(REPO) / "data" / "prompts_2types.csv").write_bytes(
        (run_dir / "inputs" / "prompts_2types.csv").read_bytes())

    rows = [int(x) for x in (run_dir / "sample_rows.txt").read_text().split()]
    summary = _instrumented_generation(run_dir, seed, rows)

    # author-script probe: one prompt through the authors' own script, unmodified
    probe_dir = run_dir / "author_probe"
    probe_dir.mkdir(exist_ok=True)
    t0 = time.time()
    _run([
        "python", "src/user_simulation.py",
        "--model", MODEL_SNAPSHOT_DIR,
        "--input-csv", "data/prompts_2types.csv",
        "--output-csv", str(probe_dir / "outputs.csv"),
        "--row-indices", str(rows[0]),
        *PRIMARY_FLAGS,
        "--seed", str(seed),
    ], cwd=REPO)
    import pandas as pd
    probe_rows = len(pd.read_csv(probe_dir / "outputs.csv"))  # CSV embeds newlines; count real rows
    probe = {"exit": 0, "seconds": round(time.time() - t0, 1),
             "rows_written": probe_rows,
             "output_csv_sha256": _sha256(probe_dir / "outputs.csv")}
    (probe_dir / "probe_meta.json").write_text(json.dumps(probe, indent=1), encoding="utf-8")

    summary["author_script_probe"] = probe
    summary["finished_utc"] = _utcnow()
    (run_dir / "smoke_metrics.json").write_text(
        json.dumps(summary, indent=1, default=str), encoding="utf-8")
    vol.commit()
    print("SMOKE COMPLETE:", run_id)
    print(json.dumps({k: summary.get(k) for k in
                      ("total_seconds", "completion_tokens", "truncated", "empty_final_answer",
                       "gpu_sampler", "tokens_per_second_decode", "scorer_plumbing",
                       "author_script_probe")}, indent=1, default=str))
    return summary


@app.function(image=data_image, volumes=work_volumes, timeout=3600, cpu=8.0, memory=32768)
def full(seed: int = 42, run_id: str = "") -> str:
    """One seeded full run (requires separate G4 approval; implemented here, NOT
    executed in G3). Slice-level resume: 2,000 prompts in slices of 256 (the
    authors' batch size); each slice is a separate author-script invocation
    writing its own CSV on the volume; completed slices are skipped on rerun;
    slices are merged at the end. No run is overwritten."""
    run_id = run_id or f"run-{_utcnow()[:10].replace('-', '')}-full{seed}"
    run_dir = Path(LOGS) / "runs" / run_id
    if not (run_dir / "inputs" / "prompts_2types.csv").exists():
        raise SystemExit(f"run {run_id} has no prep artifacts (run prep first)")
    _verify_harness()
    (Path(REPO) / "data" / "prompts_2types.csv").write_bytes(
        (run_dir / "inputs" / "prompts_2types.csv").read_bytes())
    slices_dir = run_dir / "slices"
    slices_dir.mkdir(exist_ok=True)
    import pandas as pd
    n = sum(1 for _ in open(run_dir / "inputs" / "prompts_2types.csv")) - 1
    bs = 256
    for start in range(0, n, bs):
        end = min(start + bs, n)
        slice_path = slices_dir / f"{start:05d}-{end:05d}.csv"
        if slice_path.exists():
            print("slice complete, skipping:", slice_path.name)
            continue
        _run([
            "python", "src/user_simulation.py",
            "--model", MODEL_SNAPSHOT_DIR,
            "--input-csv", "data/prompts_2types.csv",
            "--output-csv", str(slice_path),
            "--start-row", str(start), "--limit", str(end - start),
            *PRIMARY_FLAGS,
            "--seed", str(seed),
        ], cwd=REPO)
        vol.commit()
    parts = [pd.read_csv(p) for p in sorted(slices_dir.glob("*.csv"))]
    merged = pd.concat(parts, ignore_index=True)
    assert len(merged) == n, (len(merged), n)
    out = run_dir / "outputs.csv"
    merged.to_csv(out, index=False)
    (run_dir / "outputs_sha256.txt").write_text(_sha256(out), encoding="utf-8")
    vol.commit()
    print("FULL RUN COMPLETE:", run_id)
    return run_id


@app.function(image=data_image, volumes=work_volumes, timeout=3600, cpu=8.0, memory=32768)
def evaluate(run_id: str) -> None:
    """Authors' scorer + our analysis on a completed run (reads the volume)."""
    run_dir = Path(LOGS) / "runs" / run_id
    out_csv = run_dir / "outputs.csv"
    if not out_csv.exists():
        raise SystemExit(f"no outputs at {out_csv}")
    (Path(REPO) / "data" / "runs" / run_id).mkdir(parents=True, exist_ok=True)
    dst = Path(REPO) / "data" / "runs" / run_id / "outputs.csv"
    dst.write_bytes(out_csv.read_bytes())
    _run(["python", "src/evaluation.py", "--input-csv", f"data/runs/{run_id}/outputs.csv",
          "--summary-csv", f"data/runs/{run_id}/evaluation_summary.csv"], cwd=REPO)
    (run_dir / "evaluation_summary.csv").write_bytes(
        (Path(REPO) / "data" / "runs" / run_id / "evaluation_summary.csv").read_bytes())
    _run(["python", f"{SCRIPTS}/analyze.py", f"data/runs/{run_id}/outputs.csv",
          str(run_dir / "paired_analysis.json"), "--repo", REPO], cwd=REPO)
    vol.commit()
    print("EVALUATE COMPLETE:", run_id)


@app.local_entrypoint()
def main(stage: str = "prep", seed: int = 42, run_id: str = "", arm: str = "") -> None:
    if stage == "prep":
        rid = prep.remote(seed=seed, run_id=run_id)
        print("RUN_ID:", rid)
    elif stage == "smoke":
        summary = smoke.remote(seed=seed, run_id=run_id)
        print("SMOKE SUMMARY:", json.dumps(summary, indent=1, default=str)[:4000])
    elif stage == "full":
        rid = full.remote(seed=seed, run_id=run_id)
        print("RUN_ID:", rid)
    elif stage == "evaluate":
        evaluate.remote(run_id=run_id)
    elif stage == "prep_arms":
        prep_arms.remote()
    elif stage == "arm_run":
        # Eu+Au thinking traces are ~1.7x longer (measured in G3/run 1-2):
        # the 2-slice run needs ~2.2-2.8h, so the euau timeout is doubled.
        fn = arm_run.with_options(timeout=10800) if arm != "none" else arm_run
        rid = fn.remote(arm=arm, seed=seed, run_id=run_id)
        print("RUN_ID:", rid)
    elif stage == "arm_eval":
        arm_eval.remote(arm=arm, seed=seed, run_id=run_id)
    elif stage == "g4_remaining":
        # slice-corruption recovery: three slices were container-kill stubs
        # (euau-s42 slice 2, none-s44 slice 2, euau-s44 slice 1); their corrupt
        # merged outputs were deleted after backup to the private bucket. This
        # rerun regenerates exactly those slices (same run IDs, config, seeds)
        # and then evaluates all six runs.
        runs = [
            {"arm": "euau", "seed": 42, "run_id": "run-20261202-full-euau-s42"},
            {"arm": "none", "seed": 44, "run_id": "run-20261202-full-none-s44"},
            {"arm": "euau", "seed": 44, "run_id": "run-20261202-full-euau-s44"},
        ]
        evals = [
            {"arm": "none", "seed": 42, "run_id": "run-20261202-full-none-s42"},
            {"arm": "euau", "seed": 42, "run_id": "run-20261202-full-euau-s42"},
            {"arm": "none", "seed": 43, "run_id": "run-20261202-full-none-s43"},
            {"arm": "euau", "seed": 43, "run_id": "run-20261202-full-euau-s43"},
            {"arm": "none", "seed": 44, "run_id": "run-20261202-full-none-s44"},
            {"arm": "euau", "seed": 44, "run_id": "run-20261202-full-euau-s44"},
        ]
        result = g4_remaining.remote(runs=runs, evals=evals)
        print("G4_REMAINING_DONE:", json.dumps(result, indent=1, default=str))
    else:
        raise SystemExit("stage must be prep|smoke|full|evaluate|prep_arms|arm_run|arm_eval")


# ---------------- G4: per-arm runs (approved three-seed experiment) ----------------

G4_ARMS = ["none", "previous_experiences+privacy_attitudes"]
G4_SEEDS = [42, 43, 44]
G4_SLICE_ROWS = 500  # 2 slices per arm run -> 2 engine loads; resume granularity = 1 slice

ARM_RUN_TIMEOUT = 5400  # worst slice: ~2,900 s generation + ~580 s loads + slack


@app.function(image=data_image, volumes=work_volumes, timeout=3600, cpu=8.0, memory=32768)
def prep_arms() -> str:
    """G4 CPU prep: split the verified two-arm CSV into per-arm input CSVs
    (1,000 participants x 1 arm each; identical participants and ground truth
    across arms by construction of the paired manifest). Hashes recorded."""
    base = Path(LOGS) / "runs" / "g4-inputs"
    base.mkdir(parents=True, exist_ok=True)
    src = base / "prompts_2types.csv"
    if not src.exists():
        # re-derive from the pinned dataset (same code path as prep)
        _stage_data()
        src = Path(REPO) / "data" / "prompts_2types.csv"
    import pandas as pd
    df = pd.read_csv(src)
    assert len(df) == 2000, len(df)
    none_df = df[df.prompt_type == "none"].sort_values("uuid").reset_index(drop=True)
    euau_df = df[df.prompt_type == "previous_experiences+privacy_attitudes"].sort_values("uuid").reset_index(drop=True)
    assert len(none_df) == 1000 and len(euau_df) == 1000
    assert (none_df["uuid"].values == euau_df["uuid"].values).all(), "arms must be participant-paired"
    assert (none_df["responses"].astype(str).values == euau_df["responses"].astype(str).values).all()
    none_df.to_csv(base / "none.csv", index=False)
    euau_df.to_csv(base / "euau.csv", index=False)
    (base / "arm_input_sha256.json").write_text(json.dumps({
        "none.csv": _sha256(base / "none.csv"),
        "euau.csv": _sha256(base / "euau.csv"),
        "prompts_2types.csv": _sha256(src),
        "note": "identical participant order and ground truth across arms (paired manifest)",
    }, indent=1), encoding="utf-8")
    vol.commit()
    print("PREP_ARMS COMPLETE")
    return "g4-inputs"


def _arm_csv(arm: str) -> str:
    if arm in ("none",):
        return "none.csv"
    if arm in ("euau", "previous_experiences+privacy_attitudes"):
        return "euau.csv"
    raise SystemExit(f"unknown arm: {arm}")


@app.function(image=image, volumes=all_volumes, gpu="A100-80GB", timeout=ARM_RUN_TIMEOUT)
def arm_run(arm: str = "none", seed: int = 42, run_id: str = "") -> dict:
    """G4 arm run: 1,000 prompts of ONE arm under the authors' thinking config.
    Slices of 500 rows; each slice is a separate author-script invocation (its
    own engine load); completed slices are skipped on rerun (resume from the
    verified checkpoint); slices are merged into outputs.csv at the end.
    Never overwrites a completed run."""
    run_id = run_id or f"run-{_utcnow()[:10].replace('-', '')}-full-{'none' if arm == 'none' else 'euau'}-s{seed}"
    run_dir = Path(LOGS) / "runs" / run_id
    if (run_dir / "outputs.csv").exists() and (run_dir / "run_meta.json").exists():
        raise SystemExit(f"run {run_id} already complete - refusing to overwrite")
    _verify_harness()
    run_dir.mkdir(parents=True, exist_ok=True)
    fname = _arm_csv(arm)
    (Path(REPO) / "data").mkdir(parents=True, exist_ok=True)
    (Path(REPO) / "data" / fname).write_bytes((Path(LOGS) / "runs" / "g4-inputs" / fname).read_bytes())

    slices_dir = run_dir / "slices"
    slices_dir.mkdir(exist_ok=True)
    import pandas as pd
    n_rows = len(pd.read_csv(Path(LOGS) / "runs" / "g4-inputs" / fname))
    meta = {
        "run_id": run_id, "seed": seed, "arm": arm, "stage": "arm_run",
        "started_utc": _utcnow(),
        "model_revision": MODEL_REVISION, "dataset_revision": DATASET_REVISION,
        "author_code_commit": SHA, "harness_revision": HARNESS_REVISION,
        "primary_config": {k: v for k, v in ENGINE_KWARGS.items()},
        "slice_rows": G4_SLICE_ROWS, "input_rows": n_rows,
        "sampling": "all 1,000 participants of the pinned paired manifest, this arm only",
        "gpu": "A100-SXM4-80GB (TP=1, declared deviation)",
    }
    t0 = time.time()
    for start in range(0, n_rows, G4_SLICE_ROWS):
        end = min(start + G4_SLICE_ROWS, n_rows)
        slice_path = slices_dir / f"{start:05d}-{end:05d}.csv"
        if slice_path.exists():
            try:
                # completeness = every row has model content. A row is complete
                # if the thought OR the answer is non-empty (a truncated
                # generation legitimately has an empty parsed answer but a
                # real thought; a container kill leaves BOTH empty - the
                # authors' initial checkpoint writes all rows with empty
                # answers, so row COUNT alone is not evidence of completion;
                # observed in run euau-s42/none-s44 stubs, 2026-12-02/03).
                sdf = pd.read_csv(slice_path, keep_default_na=False)
                if len(sdf) == end - start and {"model_thoughts", "final_answer"} <= set(sdf.columns):
                    th = sdf["model_thoughts"].astype(str).str.strip().str.lower()
                    an = sdf["final_answer"].astype(str).str.strip().str.lower()
                    dead = ((th == "") | (th == "nan")) & ((an == "") | (an == "nan"))
                    if not bool(dead.any()):
                        print("slice complete, skipping:", slice_path.name)
                        continue
                print("incomplete slice found - rerunning from scratch:", slice_path.name)
            except Exception:
                print("unparseable slice found - rerunning from scratch:", slice_path.name)
        t_s = time.time()
        _run([
            "python", "src/user_simulation.py",
            "--model", MODEL_SNAPSHOT_DIR,
            "--input-csv", f"data/{fname}",
            "--output-csv", str(slice_path),
            "--start-row", str(start), "--limit", str(end - start),
            *PRIMARY_FLAGS,
            "--seed", str(seed),
        ], env={"FLASHINFER_JIT_CACHE_DIR": f"{CACHE}/flashinfer-jit",
                "TORCHINDUCTOR_CACHE_DIR": f"{CACHE}/torch-inductor"},
           cwd=REPO)
        (run_dir / "slice_times.json").write_text(json.dumps({
            "completed": [p.name for p in sorted(slices_dir.glob("*.csv"))],
            "elapsed_s": round(time.time() - t0, 1),
        }, indent=1), encoding="utf-8")
        vol.commit()
    parts = [pd.read_csv(p) for p in sorted(slices_dir.glob("*.csv"))]
    merged = pd.concat(parts, ignore_index=True)
    assert len(merged) == n_rows, (len(merged), n_rows)
    out = run_dir / "outputs.csv"
    merged.to_csv(out, index=False)
    meta["finished_utc"] = _utcnow()
    meta["wall_seconds"] = round(time.time() - t0, 1)
    meta["outputs_sha256"] = _sha256(out)
    (run_dir / "run_meta.json").write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")
    (run_dir / "outputs_sha256.txt").write_text(meta["outputs_sha256"], encoding="utf-8")
    vol.commit()
    print("ARM RUN COMPLETE:", run_id, "wall", meta["wall_seconds"], "s")
    return meta


@app.function(image=data_image, volumes=work_volumes, timeout=3600, cpu=8.0, memory=32768)
def arm_eval(arm: str = "none", seed: int = 42, run_id: str = "") -> None:
    """Authors' scorer + our analysis on ONE completed arm run (reads volume)."""
    run_dir = Path(LOGS) / "runs" / run_id
    out_csv = run_dir / "outputs.csv"
    if not out_csv.exists():
        raise SystemExit(f"no outputs at {out_csv}")
    (Path(REPO) / "data" / "runs" / run_id).mkdir(parents=True, exist_ok=True)
    dst = Path(REPO) / "data" / "runs" / run_id / "outputs.csv"
    dst.write_bytes(out_csv.read_bytes())
    _run(["python", "src/evaluation.py", "--input-csv", f"data/runs/{run_id}/outputs.csv",
          "--summary-csv", f"data/runs/{run_id}/evaluation_summary.csv"], cwd=REPO)
    (run_dir / "evaluation_summary.csv").write_bytes(
        (Path(REPO) / "data" / "runs" / run_id / "evaluation_summary.csv").read_bytes())
    _run(["python", f"{SCRIPTS}/analyze.py", f"data/runs/{run_id}/outputs.csv",
          str(run_dir / "paired_analysis.json"), "--repo", REPO], cwd=REPO)
    vol.commit()
    print("ARM EVAL COMPLETE:", run_id)


# ---------------- G4 detached orchestration (survives laptop shutdown) ----------------

@app.function(image=data_image, volumes=work_volumes, timeout=28800, cpu=2.0, memory=8192)
def g4_remaining(runs: list, evals: list) -> list:
    """Server-side sequential driver for the remaining G4 runs (user-approved scope:
    the six primary arm runs + their evaluation). Idempotent: a run whose
    artifacts already exist is skipped (the 'already complete' guard is treated
    as done, not a failure); any other failure is retried once, then recorded
    and the pipeline continues. Slice-level resume inside arm_run handles
    interrupted attempts. Evals run for every entry in `evals` (all six runs)."""
    done, failed = [], []
    for spec in runs:
        arm, seed, run_id = spec["arm"], spec["seed"], spec["run_id"]
        print(f"[g4_remaining] starting {run_id} ({arm}, seed {seed})", flush=True)
        meta = None
        for attempt in (1, 2):
            try:
                meta = arm_run.remote(arm=arm, seed=seed, run_id=run_id)
                break
            except SystemExit as e:
                if "already complete" in str(e):
                    print(f"[g4_remaining] {run_id} already complete - skipping", flush=True)
                    meta = {"run_id": run_id, "already_complete": True}
                    break
                print(f"[g4_remaining] {run_id} attempt {attempt} failed: {e!r}", flush=True)
                time.sleep(60)
            except Exception as e:
                print(f"[g4_remaining] {run_id} attempt {attempt} failed: {e!r}", flush=True)
                time.sleep(60)
        if meta is None:
            failed.append({"run_id": run_id, "arm": arm, "seed": seed,
                           "error": "both attempts failed - see logs"})
            continue
        done.append({"run_id": run_id, "arm": arm, "seed": seed,
                     "wall_seconds": meta.get("wall_seconds"),
                     "outputs_sha256": meta.get("outputs_sha256"),
                     "already_complete": bool(meta.get("already_complete"))})
        print(f"[g4_remaining] finished {run_id}", flush=True)
    for spec in evals:
        arm, seed, run_id = spec["arm"], spec["seed"], spec["run_id"]
        try:
            arm_eval.remote(arm=arm, seed=seed, run_id=run_id)
            print(f"[g4_remaining] evaluated {run_id}", flush=True)
        except Exception as e:
            print(f"[g4_remaining] evaluation failed for {run_id}: {e!r}", flush=True)
            failed.append({"run_id": run_id, "stage": "eval", "error": repr(e)[:200]})
    return {"completed": done, "failed": failed}
