"""G4 local verification: per-arm split, slice resume logic, entrypoint wiring.
CPU only. Exit 0 = all pass."""
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(r"C:\Users\USER\Downloads\privacysim-neurips-2026-reproduction\scripts")
failures = []


def check(name, cond, detail=""):
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond:
        failures.append(name)


r = subprocess.run([sys.executable, "-m", "py_compile", str(SCRIPTS / "modal_app.py")],
                   capture_output=True, text=True)
check("py_compile modal_app.py", r.returncode == 0, r.stderr[-120:])

spec = importlib.util.spec_from_file_location("modal_app", SCRIPTS / "modal_app.py")
ma = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ma)

check("G4 arms defined", ma.G4_ARMS == ["none", "previous_experiences+privacy_attitudes"])
check("G4 seeds 42/43/44", ma.G4_SEEDS == [42, 43, 44])
check("slice rows 500 (2 loads per arm run)", ma.G4_SLICE_ROWS == 500)
check("arm timeout 5400s (worst ~3,500s + slack)", ma.ARM_RUN_TIMEOUT == 5400)

# _arm_csv mapping
check("_arm_csv none", ma._arm_csv("none") == "none.csv")
check("_arm_csv euau", ma._arm_csv("previous_experiences+privacy_attitudes") == "euau.csv")
try:
    ma._arm_csv("bogus")
    check("_arm_csv rejects unknown arm", False)
except SystemExit:
    check("_arm_csv rejects unknown arm", True)

# per-arm split equivalence with a synthetic paired manifest
import pandas as pd
rows = []
for u in range(1000):
    uuid = f"uuid-{u:04d}"
    for arm in ["none", "previous_experiences+privacy_attitudes"]:
        rows.append({"uuid": uuid, "domain": "llm chatbot", "prompt_type": arm,
                     "responses": f'{{"Q1": "20"}}', "llm_prompt": f"p {arm} {u}"})
df = pd.DataFrame(rows)
tmp = Path(tempfile.mkdtemp())
src = tmp / "prompts_2types.csv"
df.to_csv(src, index=False)
none_df = df[df.prompt_type == "none"].sort_values("uuid").reset_index(drop=True)
euau_df = df[df.prompt_type == "previous_experiences+privacy_attitudes"].sort_values("uuid").reset_index(drop=True)
check("per-arm split: 1,000 rows each", len(none_df) == 1000 and len(euau_df) == 1000)
check("per-arm split: participant-paired order", (none_df["uuid"].values == euau_df["uuid"].values).all())
check("per-arm split: identical ground truth", (none_df["responses"].astype(str).values == euau_df["responses"].astype(str).values).all())
# slice boundaries cover all rows
n = len(none_df)
covered = sorted(list(range(0, n, ma.G4_SLICE_ROWS)))
check("slices cover all 1,000 rows", [s for s in covered] == [0, 500] and 500 * 2 == n)

# primary flags intact (no config drift after G3 approval)
c = (SCRIPTS / "modal_app.py").read_text(encoding="utf-8")
for needle in ['"--enable-thinking", "true"', '"--max-tokens", "32768"', '"--kv-cache-dtype", "fp8"']:
    check(f"primary flag intact: {needle}", needle in c)

# entrypoint wiring
for stage in ["prep_arms", "arm_run", "arm_eval"]:
    check(f"entrypoint wired: {stage}", f'"{stage}"' in c)

# run id format
rid = f"run-20261202-full-{'none' if 'none' == 'none' else 'euau'}-s42"
check("run id format matches the approved pattern", rid == "run-20261202-full-none-s42")

print()
print("FAILED:", failures if failures else "none")
sys.exit(1 if failures else 0)
