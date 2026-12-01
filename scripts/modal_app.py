"""Modal execution path for the PrivacySIM reproduction.

Use this only if Hugging Face Jobs stays 403. It runs the SAME pinned author code,
the same two prompt arms and the same scorer — it changes the machine, not the method.

Setup once (on the participant's own Modal allocation):

    pip install modal
    modal token new
    modal secret create huggingface HF_TOKEN=hf_...        # for pushing results
    modal run modal_app.py::audit                          # CPU, free tier, gates the run
    modal run modal_app.py::smoke                          # 1x A100-80GB, 50 prompts
    modal run modal_app.py::full                           # 1x A100-80GB, 2000 prompts
    modal run modal_app.py::evaluate                       # CPU

Deviations, identical to the HF-Jobs path: 1 GPU instead of 8, max_tokens 1024 instead of
32768, thinking disabled (the authors use enable_thinking=true, reasoning_effort=medium).

NOTE: written against modal 1.x (`modal.App(name, image=...)`, `@app.function`,
`@app.local_entrypoint`). It has NOT been executed here — no Modal credentials — so treat the
`modal run` output as the first real test of it.
"""
import os
import subprocess

import modal

REPO = "/opt/PrivacySIM"
SCRIPTS = "/opt/repro"
SHA = "2429c8a1b98d392cb0539ab0dbb49621112c2c74"
DATA = "/data"
LOGS = "/logs"
CACHE = "/hf"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "git-lfs")
    # vllm pulls the matching torch; transformers is pinned to the authors' tested combo
    .pip_install("vllm==0.19.0", "transformers==5.6.2", "pandas", "datasets", "huggingface_hub")
    .run_commands(
        f"git clone https://github.com/james-flemings/PrivacySIM {REPO}",
        f"cd {REPO} && git checkout {SHA}",
        # harness scripts (audit/smoke/analyze) live in the public dataset repo, not in this image
        f"mkdir -p {SCRIPTS} && python -c \"from huggingface_hub import hf_hub_download as d; "
        f"[d('saaga/privacysim-repro', f, repo_type='dataset', local_dir='{SCRIPTS}') for f in "
        f"['audit_manifest.py','smoke50.py','analyze.py','privacysim_run.sh']]\"",
    )
)

app = modal.App("privacysim-repro", image=image)

vol = modal.Volume.from_name("privacysim-work", create_if_missing=True)
hf_cache = modal.Volume.from_name("privacysim-hf-cache", create_if_missing=True)
volumes = {LOGS: vol, DATA: vol, CACHE: hf_cache}


def _run(cmd: list[str], env: dict | None = None) -> None:
    e = dict(os.environ, HF_HOME=CACHE, TOKENIZERS_PARALLELISM="false")
    e.update(env or {})
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=REPO, env=e)


def _stage_data() -> None:
    _run([
        "python", "-c",
        "from datasets import load_dataset;"
        "load_dataset('jamesflemings/PrivacySIM','sampled',split='train',"
        "revision='5de159f00bfac2ca2e7f4a50698ead7baf16d6bd')"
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


@app.function(volumes=volumes, timeout=1800, cpu=8.0, memory=32768)
def audit() -> None:
    _stage_data()
    _run(["python", f"{SCRIPTS}/audit_manifest.py", "--repo", REPO, "--out", f"{LOGS}/manifest_audit.json"])
    vol.commit()


@app.function(volumes=volumes, gpu="A100-80GB", timeout=3600)
def smoke() -> None:
    _stage_data()
    _run([
        "python", f"{SCRIPTS}/smoke50.py", "--repo", REPO,
        "--input-csv", f"{REPO}/data/prompts_2types.csv",
        "--out-csv", f"{LOGS}/smoke50_outputs.csv", "--max-tokens", "1024",
        "--enable-thinking", "false", "--tensor-parallel-size", "1",
    ])
    vol.commit()


@app.function(volumes=volumes, gpu="A100-80GB", timeout=7200)
def full() -> None:
    _stage_data()
    _run([
        "python", "src/user_simulation.py",
        "--model", "Qwen/Qwen3.5-27B",
        "--input-csv", "data/prompts_2types.csv",
        "--output-csv", "data/runs/qwen3.5_27B/outputs.csv",
        "--tensor-parallel-size", "1", "--gpu-memory-utilization", "0.90",
        "--max-model-len", "8192", "--max-num-seqs", "128", "--batch-size", "64",
        "--kv-cache-dtype", "fp8", "--reasoning-parser", "qwen3",
        "--enable-thinking", "false", "--reasoning-effort", "medium",
        "--temperature", "1.0", "--top-p", "0.95", "--top-k", "20",
        "--seed", "42", "--max-tokens", "1024",
    ])
    vol.commit()


@app.function(volumes=volumes, timeout=1800, cpu=8.0, memory=32768)
def evaluate() -> None:
    _run([
        "python", "src/evaluation.py",
        "--input-csv", "data/runs/qwen3.5_27B/outputs.csv",
        "--summary-csv", "data/runs/qwen3.5_27B/evaluation_summary.csv",
    ])
    _run(["python", f"{SCRIPTS}/analyze.py", "data/runs/qwen3.5_27B/outputs.csv",
          f"{LOGS}/paired_analysis.json"])
    vol.commit()


@app.local_entrypoint()
def main(stage: str = "audit") -> None:
    {"audit": audit, "smoke": smoke, "full": full, "evaluate": evaluate}[stage].remote()
