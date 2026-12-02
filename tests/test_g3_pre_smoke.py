"""G3 pre-smoke local verification: syntax, config assertions, unit tests.
CPU only. Exit 0 = all pass."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(r"C:\Users\USER\Downloads\privacysim-neurips-2026-reproduction\scripts")
failures = []


def check(name, cond, detail=""):
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond:
        failures.append(name)


# 1. syntax
for f in ["modal_app.py", "smoke50.py", "analyze.py", "audit_manifest.py"]:
    r = subprocess.run([sys.executable, "-m", "py_compile", str(SCRIPTS / f)],
                       capture_output=True, text=True)
    check(f"py_compile {f}", r.returncode == 0, r.stderr[-120:])
c = (SCRIPTS / "privacysim_run.sh").read_text(encoding="utf-8")
import re
blocks = re.findall(r"python - <<'PY'\n(.*?)\nPY", c, flags=re.S)
for i, b in enumerate(blocks):
    try:
        compile(b, f"<heredoc-{i}>", "exec")
        check(f"driver heredoc {i} compiles", True)
    except SyntaxError as e:
        check(f"driver heredoc {i} compiles", False, str(e))

# 2. primary-config assertions (P0-1)
ma = (SCRIPTS / "modal_app.py").read_text(encoding="utf-8")
required = [
    ('"--enable-thinking", "true"', "thinking enabled"),
    ('"--reasoning-effort", "medium"', "effort medium"),
    ('"--max-tokens", "32768"', "max_tokens 32768"),
    ('"--max-model-len", "32768"', "max_model_len 32768"),
    ('"--presence-penalty", "0.0"', "presence 0.0"),
    ('"--kv-cache-dtype", "fp8"', "kv fp8"),
    ('"--reasoning-parser", "qwen3"', "qwen3 parser"),
    ('"--batch-size", "256"', "batch 256"),
    ('"--tensor-parallel-size", "1"', "TP=1 documented deviation"),
]
for needle, label in required:
    check(f"P0-1 flag: {label}", needle in ma)
check("P0-1 no non-thinking leftovers", '"--enable-thinking", "false"' not in ma)
check("P0-1 no 1024-token leftovers", '"--max-tokens", "1024"' not in ma)
sh = c
check("P0-1 driver thinking config", "--enable-thinking true" in sh and "--max-tokens 32768" in sh)
check("P0-5 volume run paths", "$LOGS/runs" in sh and "$RUN_DIR/slices" in sh and "/logs/runs/<run_id>" in ma)

# 3. unit tests against the new modules (import without hydration)
spec = importlib.util.spec_from_file_location("modal_app", SCRIPTS / "modal_app.py")
ma_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ma_mod)
check("modal_app imports (no GPU needed)", True)

import pandas as pd
import tempfile, os
tmp = Path(tempfile.mkdtemp())
rows = []
for dom in ["llm chatbot", "llm healthcare consultation", "ai agent permissions",
            "chatbot group chat", "llm conversational agents"]:
    for u in range(25):
        for arm in ["none", "previous_experiences+privacy_attitudes"]:
            rows.append({"uuid": f"{dom}-{u}", "domain": dom, "prompt_type": arm,
                         "llm_prompt": f"prompt {dom} {u} {arm}"})
df = pd.DataFrame(rows)
csv = tmp / "prompts_2types.csv"
df.to_csv(csv, index=False)
idx, manifest = ma_mod._stratified_sample(str(csv), 20, seed=42)
check("stratified sample: 200 rows", len(idx) == 200, len(idx))
check("stratified sample: 20 uuids/study",
      all(sum(1 for m in manifest if m["domain"] == d) == 40 for d in set(m["domain"] for m in manifest)))
check("stratified sample: both arms per uuid",
      all(len({m["prompt_type"] for m in manifest if m["uuid"] == u}) == 2
          for u in set(m["uuid"] for m in manifest)))
idx2, _ = ma_mod._stratified_sample(str(csv), 20, seed=42)
check("stratified sample: deterministic", idx2 == idx)
idx3, _ = ma_mod._stratified_sample(str(csv), 20, seed=43)
check("stratified sample: seed 43 differs from 42", idx3 != idx)

# 4. engine-kwargs mirror the authors' build_llm (source-level; vllm not importable locally)
usim_src = Path(r"C:\Users\USER\privacysim-audit-work\PrivacySIM\src\user_simulation.py").read_text(encoding="utf-8")
ekw = str(ma_mod.ENGINE_KWARGS)
for kw, val in [("mamba_cache_mode", "align"), ("mamba_block_size", "8"),
                ("language_model_only", "True"), ("attention_backend", "flashinfer"),
                ("performance_mode", "interactivity"), ("max_num_batched_tokens", "2048"),
                ("enable_chunked_prefill", "True"), ("enable_prefix_caching", "True")]:
    in_author = kw in usim_src
    in_ours = kw in ekw
    check(f"authors' kwarg mirrored: {kw}", in_author and in_ours)
check("ENGINE_KWARGS values match authors' build_llm",
      ma_mod.ENGINE_KWARGS["max_num_batched_tokens"] == 2048
      and ma_mod.ENGINE_KWARGS["mamba_cache_mode"] == "align"
      and ma_mod.ENGINE_KWARGS["mamba_block_size"] == 8
      and ma_mod.ENGINE_KWARGS["performance_mode"] == "interactivity"
      and ma_mod.ENGINE_KWARGS["max_num_seqs"] == 256)

# 5. model/dataset pins
check("model revision pinned", ma_mod.MODEL_REVISION == "81a287ca484a5e71148f5beb7f367bb5286d70f9")
check("snapshot path contains qwen3.5 (M-4 trap guarded)",
      "qwen3.5" in ma_mod.MODEL_SNAPSHOT_DIR.lower())
check("seeds 42/43/44 declared", ma_mod.FULL_SEEDS == [42, 43, 44])
check("R-4 harness pin placeholder present (to be filled post-sync)",
      "TO_BE_PINNED_AFTER_SYNC" in ma_mod.HARNESS_REVISION)

# 6. smoke50 sanity: flags accepted (parse-only)
r = subprocess.run([sys.executable, str(SCRIPTS / "smoke50.py"), "--help"],
                   capture_output=True, text=True)
for flag in ["--reasoning-effort", "--presence-penalty", "--kv-cache-dtype",
             "--max-model-len", "--batch-size", "--per-study"]:
    check(f"smoke50 accepts {flag}", flag in r.stdout)
check("smoke50 verified pricing constant", "2.689" in (SCRIPTS / "smoke50.py").read_text(encoding="utf-8"))

print()
print("FAILED:", failures if failures else "none")
sys.exit(1 if failures else 0)
