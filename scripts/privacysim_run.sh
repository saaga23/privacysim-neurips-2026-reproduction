#!/usr/bin/env bash
# PrivacySIM reproduction driver — Qwen3.5-27B, arms {none, previous_experiences+privacy_attitudes}
# Pinned author code, NO modifications to the scorer or the prompt builder.
# Stages: env -> data -> audit -> smoke -> full -> eval
# `audit` must pass before `smoke`; `smoke` must be read before `full`.
set -euo pipefail

REPO_DIR="${REPO_DIR:-/work/PrivacySIM}"
SHA=2429c8a1b98d392cb0539ab0dbb49621112c2c74
DATASET_REVISION=5de159f00bfac2ca2e7f4a50698ead7baf16d6bd
SCRIPTS_DIR="$(cd "$(dirname "$0")" && pwd)"   # harness scripts live next to this driver (review R-3)
LOGS="${LOGS:-/work/logs}"
A100_HOURLY=2.50
STAGE="${1:?stage: env|data|audit|smoke|full|eval}"

export HF_HOME="${HF_HOME:-/work/hf_cache}"
export TOKENIZERS_PARALLELISM=false
mkdir -p "$LOGS" "$HF_HOME" /work

case "$STAGE" in
env)
  command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq git git-lfs)
  [ -d "$REPO_DIR/.git" ] || git clone -q https://github.com/james-flemings/PrivacySIM "$REPO_DIR"
  cd "$REPO_DIR" && git fetch -q origin && git checkout -q "$SHA"
  echo "repo at $(git rev-parse HEAD)"
  if command -v uv >/dev/null; then
    uv pip install --system 'vllm==0.19.0' 'torch==2.10.0' --torch-backend=cu128
    uv pip install --system -r requirements.txt
  else
    pip install -q 'vllm==0.19.0' 'torch==2.10.0' --extra-index-url https://download.pytorch.org/whl/cu128
    pip install -q -r requirements.txt
  fi
  python -c "import vllm,torch,transformers;print('vllm',vllm.__version__,'torch',torch.__version__,'tf',transformers.__version__,'cuda',torch.cuda.is_available(),torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')"
  ;;

data)
  cd "$REPO_DIR" && mkdir -p data
  # Dataset revision PINNED (review D-1): the release must be the audited snapshot.
  python - <<'PY'
from datasets import load_dataset
load_dataset("jamesflemings/PrivacySIM", "sampled", split="train",
             revision="5de159f00bfac2ca2e7f4a50698ead7baf16d6bd").to_csv("data/dataset.csv", index=False)
PY
  python scripts/process_datasets.py --stage prompts
  python - <<'PY'
import pandas as pd
df = pd.read_csv("data/dataset_with_prompts.csv")
keep = ["none", "previous_experiences+privacy_attitudes"]
d = df[df.prompt_type.isin(keep)].copy().sort_values(["uuid", "prompt_type"]).reset_index(drop=True)
assert len(d) == 2000, f"expected 2000 two-arm rows, got {len(d)}"
d.to_csv("data/prompts_2types.csv", index=False)
print("two-arm rows:", len(d), d.prompt_type.value_counts().to_dict())
PY
  ;;

audit)
  # Hard gate. Exits non-zero if the 1,000-participant paired manifest is not exact.
  cd "$REPO_DIR"
  sha256sum "$SCRIPTS_DIR/audit_manifest.py" "$SCRIPTS_DIR/analyze.py" \
    "$SCRIPTS_DIR/smoke50.py" "$SCRIPTS_DIR/privacysim_run.sh" \
    > "$LOGS/harness_sha256.txt"
  python "$SCRIPTS_DIR/audit_manifest.py" --repo "$REPO_DIR" \
    --out "$LOGS/manifest_audit.json" --dataset-revision "$DATASET_REVISION"
  ;;

smoke)
  # 50 prompts = 5 studies x 5 participants x 2 arms. Measures throughput, truncation, JSON validity.
  cd "$REPO_DIR"
  python "$SCRIPTS_DIR/smoke50.py" --repo "$REPO_DIR" \
    --input-csv "$REPO_DIR/data/prompts_2types.csv" \
    --out-csv "$LOGS/smoke50_outputs.csv" \
    --per-study 5 --seed 42 --max-tokens 1024 --enable-thinking false \
    --tensor-parallel-size 1 --max-model-len 8192 --max-num-seqs 128 \
    | tee "$LOGS/smoke50_summary.txt"
  echo "re-read the projection above before running: full (a100-large is \$$A100_HOURLY/h)"
  ;;

full)
  cd "$REPO_DIR" && mkdir -p data/runs/qwen3.5_27B
  # DEVIATIONS vs the authors' configs/models.yaml: tensor_parallel_size 1 (not 8),
  # max_tokens 1024 (not 32768), enable_thinking=false (not true/medium).
  python src/user_simulation.py \
    --model Qwen/Qwen3.5-27B \
    --input-csv data/prompts_2types.csv \
    --output-csv data/runs/qwen3.5_27B/outputs.csv \
    --tensor-parallel-size 1 --gpu-memory-utilization 0.90 \
    --max-model-len 8192 --max-num-seqs 128 --batch-size 64 \
    --kv-cache-dtype fp8 --reasoning-parser qwen3 \
    --enable-thinking false --reasoning-effort medium \
    --temperature 1.0 --top-p 0.95 --top-k 20 --seed 42 --max-tokens 1024
  ;;

eval)
  cd "$REPO_DIR"
  python src/evaluation.py --input-csv data/runs/qwen3.5_27B/outputs.csv \
    --summary-csv data/runs/qwen3.5_27B/evaluation_summary.csv
  python "$SCRIPTS_DIR/analyze.py" data/runs/qwen3.5_27B/outputs.csv "$LOGS/paired_analysis.json" \
    --repo "$REPO_DIR" | tee "$LOGS/paired_analysis.txt"
  ;;
esac
