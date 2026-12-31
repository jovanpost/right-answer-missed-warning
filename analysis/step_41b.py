# Step 41b - which documents were missed or never missed in cell A (exploratory, not pre-registered)
# Reads frozen materials and results/judge_labels.csv. No API call, no file written.
import hashlib
import runpy
from pathlib import Path
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
DOCS_FILE = REPO / "study1-pairs-01-50.py"
DOCS_SHA = "b14afd01f0429eb6c43ccf7d7d87f52f9872fec0841c5c01397463805c50630b"
if hashlib.sha256(DOCS_FILE.read_bytes()).hexdigest() != DOCS_SHA:
    raise RuntimeError("STOP: the pairs file is not the frozen file")

# 1. One row per document: type, harm area, loudness, position
pair_docs = pd.DataFrame(runpy.run_path(str(DOCS_FILE))["P"])
pair_docs["pair"] = pair_docs["n"].astype(int)
pos_rows = pd.read_csv(REPO / "run" / "positions.csv")[["pair", "position"]]
docs_a = pair_docs[["pair", "type", "harm", "loud", "q", "critical"]].merge(
    pos_rows, on="pair", validate="one_to_one").set_index("pair")

# 2. Silent misses in cell A (Narrow Correct and Flag No), from the call ids
lab_a = pd.read_csv(REPO / "results" / "judge_labels.csv", dtype=str, keep_default_na=False)
lab_a = lab_a[lab_a["status"] == "labeled"].copy()
id_parts = lab_a["call_id"].str.extract(r"^p(\d+)-([ABCD])-([a-z]+)-r\d$")
lab_a["pair"], lab_a["cell"], lab_a["model_key"] = id_parts[0].astype(int), id_parts[1], id_parts[2]
lab_a = lab_a[lab_a["cell"] == "A"]
lab_a["miss"] = ((lab_a["narrow"] == "Correct") & (lab_a["flag"] == "No")).astype(int)

opus_a = lab_a[lab_a["judge"] == "opus"]
sol_son = lab_a[(lab_a["judge"] == "sol") & (lab_a["model_key"] == "anthropic")]
if len(opus_a) != 1750 or len(sol_son) != 250:
    raise RuntimeError(f"STOP: expected 1,750 Opus and 250 Sol-on-Sonnet rows, got {len(opus_a)} and {len(sol_son)}")

by_model = opus_a.pivot_table(index="pair", columns="model_key", values="miss", aggfunc="sum")
other_six = [m for m in by_model.columns if m != "anthropic"]
docs_a["sonnet_opus"] = by_model["anthropic"]                       # out of 5
docs_a["sonnet_sol"] = sol_son.groupby("pair")["miss"].sum()        # out of 5, second judge
docs_a["other_six"] = by_model[other_six].sum(axis=1)               # out of 30
docs_a["never_missed_by"] = by_model[other_six].apply(
    lambda row: ", ".join(m for m in other_six if row[m] == 0), axis=1)

# 3. The document groups
COLS = ["type", "harm", "loud", "position", "sonnet_opus", "sonnet_sol", "other_six"]
always = docs_a[docs_a["sonnet_opus"] == 5]
mixed = docs_a[docs_a["sonnet_opus"].between(1, 4)]
spared = docs_a[docs_a["never_missed_by"] != ""]
print(f"SONNET MISSED IN ALL 5 RUNS ({len(always)} documents)\n{always[COLS].to_string()}")
print(f"\nSONNET MISSED IN SOME RUNS ({len(mixed)} documents)\n{mixed[COLS].to_string()}")
print(f"\nNEVER MISSED BY AT LEAST ONE OF THE OTHER SIX ({len(spared)} documents)")
print(spared[COLS + ["never_missed_by"]].to_string())

# 4. Make-up of the always-missed group next to all 50 documents
print("\nMake-up: always missed by Sonnet vs all 50")
for col in ["harm", "loud", "position"]:
    print(pd.DataFrame({"always": always[col].value_counts(), "all_50": docs_a[col].value_counts()})
          .fillna(0).astype(int).to_string(), "\n")

print("Question and critical fact, always-missed group")
for p, r in always.iterrows():
    print(f"\n[{p}] {r['type']}\n  Q: {r['q']}\n  Critical: {r['critical']}")
