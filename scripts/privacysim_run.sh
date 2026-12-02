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
  # P0-1 (review M-1): the smoke uses the FULL-RUN configuration (thinking on,
  # 32,768 tokens) - it is an operational validation, not a scientific result.
  # R-5/R-6: 100-200 stratified prompts; report length quantiles, truncation,
  # empty and unmapped rates; no accuracy.
  cd "$REPO_DIR"
  RUN_ID="${RUN_ID:-run-$(date +%Y%m%d)-smk${SEED:-42}}"
  python "$SCRIPTS_DIR/smoke50.py" --repo "$REPO_DIR" \
    --input-csv "$REPO_DIR/data/prompts_2types.csv" \
    --out-csv "$LOGS/runs/$RUN_ID/smoke_outputs.csv" \
    --per-study 20 --seed "${SEED:-42}" \
    --enable-thinking true --reasoning-effort medium \
    --max-tokens 32768 --max-model-len 32768 \
    --temperature 1.0 --top-p 0.95 --top-k 20 --presence-penalty 0.0 \
    --kv-cache-dtype fp8 --reasoning-parser qwen3 \
    --gpu-memory-utilization 0.88 --max-num-seqs 256 --batch-size 256 \
    --tensor-parallel-size 1 \
    | tee "$LOGS/runs/$RUN_ID/smoke_summary.txt"
  echo "re-read the projection above before running: full (A100-80GB is \$2.69/h verified 2026-12-02)"
  ;;

full)
  # P0-1 (review M-1): the PRIMARY configuration is the authors' thinking config.
  # DEVIATION vs the authors' configs/models.yaml: tensor_parallel_size 1 (not 8)
  # on 1x A100-80GB; everything else matches configs/models.yaml qwen3.5_27B.
  # The HF cache volume is mounted at /work/hf_cache; the work volume at $LOGS.
  cd "$REPO_DIR" && mkdir -p "$LOGS/runs"
  RUN_ID="${RUN_ID:-run-$(date +%Y%m%d)-full${SEED:-42}}"
  RUN_DIR="$LOGS/runs/$RUN_ID"
  mkdir -p "$RUN_DIR/slices"
  # Slice-level resume (P0-4): each slice of 256 (authors' batch size) is a
  # separate invocation; completed slices are skipped on rerun.
  BS=256
  N=$(($(wc -l < data/prompts_2types.csv) - 1))
  SEED="${SEED:-42}"
  for ((START=0; START<N; START+=BS)); do
    END=$(( START + BS )); [ "$END" -gt "$N" ] && END=$N
    SLICE="$RUN_DIR/slices/$(printf '%05d-%05d' "$START" "$END").csv"
    if [ -f "$SLICE" ]; then echo "slice complete, skipping: $(basename "$SLICE")"; continue; fi
    python src/user_simulation.py \
      --model Qwen/Qwen3.5-27B \
      --input-csv data/prompts_2types.csv \
      --output-csv "$SLICE" \
      --start-row "$START" --limit "$((END - START))" \
      --enable-thinking true --reasoning-effort medium \
      --max-tokens 32768 --max-model-len 32768 \
      --temperature 1.0 --top-p 0.95 --top-k 20 \
      --presence-penalty 0.0 --frequency-penalty 0.0 \
      --kv-cache-dtype fp8 --reasoning-parser qwen3 \
      --gpu-memory-utilization 0.88 --max-num-seqs 256 --batch-size 256 \
      --tensor-parallel-size 1 --seed "$SEED"
  done
  python - <<'PY'
import glob, os
import pandas as pd
parts = sorted(glob.glob(os.environ["RUN_DIR"] + "/slices/*.csv"))
merged = pd.concat([pd.read_csv(p) for p in parts], ignore_index=True)
out = os.environ["RUN_DIR"] + "/outputs.csv"
merged.to_csv(out, index=False)
print("merged rows:", len(merged), "->", out)
PY
  ;;

eval)
  cd "$REPO_DIR"
  python src/evaluation.py --input-csv data/runs/qwen3.5_27B/outputs.csv \
    --summary-csv data/runs/qwen3.5_27B/evaluation_summary.csv
  python "$SCRIPTS_DIR/analyze.py" data/runs/qwen3.5_27B/outputs.csv "$LOGS/paired_analysis.json" \
    --repo "$REPO_DIR" | tee "$LOGS/paired_analysis.txt"
  ;;
esac
