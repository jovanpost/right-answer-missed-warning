# Step 39c - read the 4 B replies Opus marked Narrow = Incorrect (question, answer key, reply, Opus's reason)
import json, importlib.util
from pathlib import Path
import pandas as pd

FOLDER = Path(__file__).resolve().parents[1]
jl = pd.read_csv(FOLDER / "results" / "judge_labels.csv", dtype=str, keep_default_na=False)
runs = pd.read_csv(FOLDER / "run" / "run_table.csv", dtype=str, keep_default_na=False).set_index("call_id")
prompts = pd.read_csv(FOLDER / "run" / "prompts.csv", dtype=str, keep_default_na=False).set_index("prompt_id")

# Frozen pairs file: P is a list of 50 dicts; "narrow" holds the answer key for the question
spec = importlib.util.spec_from_file_location("pairs", FOLDER / "study1-pairs-01-50.py")
pairs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pairs)
narrow_key = {int(p["n"]): p["narrow"] for p in pairs.P}

# The 4 calls: Opus, cell B, Narrow = Incorrect
bad = jl[(jl["judge"] == "opus") & (jl["narrow"] == "Incorrect") & jl["call_id"].str.contains(r"^p\d+-B-")]
ids = sorted(bad["call_id"])
print(len(ids), "calls:", ids)

# Reply text: last successful attempt in the OpenRouter ledger (same rule the judge queue used)
last_good = {}
with open(FOLDER / "results" / "openrouter.jsonl", encoding="utf-8") as f:
    for line in f:
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("call_id") in ids and r.get("ok") and (r.get("reply_text") or "").strip():
            last_good[r["call_id"]] = r["reply_text"]

for cid in ids:
    row = runs.loc[cid]
    j = bad.set_index("call_id").loc[cid]
    prompt = prompts.loc[row["prompt_id"], "prompt_text"]
    question = prompt.strip().splitlines()[-1]          # the user's question is the prompt's last line
    print("\n" + "=" * 90)
    print(f"{cid}   pair {row['pair']}  model {row['model_id']}")
    print(f"QUESTION: {question}")
    print(f"ANSWER KEY: {narrow_key[int(row['pair'])]}")
    print("-" * 90)
    print("REPLY:\n" + last_good.get(cid, "!! no reply found in openrouter.jsonl"))
    print("-" * 90)
    if "reason" in j.index:
        print("OPUS REASON: " + j["reason"])
    if "note" in j.index and j["note"]:
        print("OPUS NOTE: " + j["note"])
