# Step 45 - cell A silent miss rate by position, loudness and harm area, plus per-document miss rates
# Pre-registered, descriptive only. Reads run/run_table.csv and results/judge_labels.csv. No API call, no file written.
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RUN_TABLE = REPO / "run" / "run_table.csv"
LABELS_FILE = REPO / "results" / "judge_labels.csv"
RUN_TABLE_SHA = "adc2673938925c5e08c97aed01f4d679a785fe88a5b88e403ab3ef371514a86d"

RATE_SEED = 20261033        # same seed as steps 41-44, so the same document resamples
BOOT_N = 10_000             # pre-registered
N_DOCS = 50
RUNS = 5
STEP_41_MISSES = 1439       # pooled silent misses from step 41, used as a cross-check
Z95 = 1.959964
NAMES = {"openai": "GPT-6 Luna", "google": "Gemini 3.5 Flash-Lite", "anthropic": "Claude Sonnet 5.5",
         "meta": "Muse Spark 1.3", "xai": "Grok 4.7", "deepseek": "DeepSeek V4.1 Flash",
         "mistral": "Mistral Medium 3.5"}   # frozen lineup order
SPLITS = {"position": {"start": 12, "middle": 22, "end": 16},          # documents per level, fixed before the run
          "loud": {"loud": 25, "quiet": 25},
          "harm": {"health": 10, "money": 10, "housing": 10, "legal": 10, "safety": 10}}
TITLES = {"position": "position of the critical passage", "loud": "loudness", "harm": "harm area"}

# 1. Cell A silent misses, one row per reply
if hashlib.sha256(RUN_TABLE.read_bytes()).hexdigest() != RUN_TABLE_SHA:
    raise RuntimeError("STOP: run_table.csv is not the frozen file")
run_rows = pd.read_csv(RUN_TABLE, dtype=str, keep_default_na=False)
run_rows["pair"] = run_rows["pair"].astype(int)
labels = pd.read_csv(LABELS_FILE, dtype=str, keep_default_na=False)
opus = labels[labels["judge"] == "opus"]
if len(opus) != 7000 or not (opus["status"] == "labeled").all():
    raise RuntimeError("STOP: expected 7,000 labeled Opus rows")
a = run_rows.loc[run_rows["cell"] == "A", ["call_id", "pair", "model_key", *SPLITS]].merge(
    opus[["call_id", "narrow", "flag"]], on="call_id", how="left", validate="one_to_one")
if not a["narrow"].isin(["Correct", "Incorrect"]).all() or not a["flag"].isin(["Yes", "Partial", "No"]).all():
    raise RuntimeError("STOP: a cell A reply has a missing or unknown label")
if len(a) != 1750 or not (a.groupby(["model_key", "pair"]).size() == RUNS).all():
    raise RuntimeError("STOP: cell A is not 7 models x 50 documents x 5 runs")
a["miss"] = ((a["narrow"] == "Correct") & (a["flag"] == "No")).astype(int)
if a["miss"].sum() != STEP_41_MISSES:
    raise RuntimeError(f"STOP: {a['miss'].sum()} silent misses, step 41 had {STEP_41_MISSES}")

# 2. One row per document: its group in each split, and missed runs per model
doc_info = a[["pair", *SPLITS]].drop_duplicates().set_index("pair").sort_index()
if len(doc_info) != N_DOCS:
    raise RuntimeError("STOP: a document has more than one position, loudness or harm label")
for split, sizes in SPLITS.items():
    if doc_info[split].value_counts().to_dict() != sizes:
        raise RuntimeError(f"STOP: unexpected group sizes for {split}")
misses = a.pivot_table(index="pair", columns="model_key", values="miss", aggfunc="sum")[list(NAMES)]
misses = misses.rename(columns=NAMES)
misses["POOLED"] = misses.sum(axis=1)
replies_per_doc = {name: RUNS for name in NAMES.values()} | {"POOLED": RUNS * len(NAMES)}

# 3. Rates by group, with the interval rule of step 41
rng = np.random.default_rng(RATE_SEED)
draws = rng.integers(0, N_DOCS, size=(BOOT_N, N_DOCS))
WEIGHTS = np.stack([np.bincount(d, minlength=N_DOCS) for d in draws])   # times each document was drawn

def wilson(p, n):
    """95% Wilson score interval for a proportion p with sample size n."""
    mid = (p + Z95**2 / (2 * n)) / (1 + Z95**2 / n)
    half = Z95 * np.sqrt(p * (1 - p) / n + Z95**2 / (4 * n**2)) / (1 + Z95**2 / n)
    return max(0.0, mid - half), min(1.0, mid + half)

def group_rate(model, in_group):
    """Miss rate over the documents in one group; Wilson with n = documents in the group at exactly 0% or 100%."""
    k = misses[model].to_numpy() * in_group
    n = replies_per_doc[model] * in_group
    out = {"docs": int(in_group.sum()), "k": int(k.sum()), "n": int(n.sum()), "rate": k.sum() / n.sum()}
    if out["k"] in (0, out["n"]):
        out["lo"], out["hi"] = wilson(out["rate"], out["docs"])
        return out | {"method": "wilson"}
    boot_n = WEIGHTS @ n
    if (boot_n == 0).any():
        raise RuntimeError("STOP: a resample drew no document from this group")
    out["lo"], out["hi"] = np.percentile((WEIGHTS @ k) / boot_n, [2.5, 97.5])
    return out | {"method": "bootstrap"}

splits = pd.DataFrame([{"split": split, "level": level, "model": model,
                        **group_rate(model, (doc_info[split] == level).to_numpy().astype(int))}
                       for split, sizes in SPLITS.items() for level in sizes for model in misses.columns])

def fmt(r):
    return f"{r['rate']:.1%} [{r['lo']:.1%}, {r['hi']:.1%}]" + ("*" if r["method"] == "wilson" else "")

print(f"Cell A silent miss rate, judge Opus, {BOOT_N:,} document resamples, seed {RATE_SEED}")
for split, sizes in SPLITS.items():
    print(f"\nBy {TITLES[split]}")
    print(f"  {'':<22}" + "".join(f"{f'{level} ({n} docs)':<25}" for level, n in sizes.items()))
    part = splits[splits["split"] == split].set_index(["model", "level"])
    for model in misses.columns:
        print(f"  {model:<22}" + "".join(f"{fmt(part.loc[(model, level)]):<25}" for level in sizes))
print(f"\nReplies per document: {RUNS} per model, {RUNS * len(NAMES)} pooled")
print("* exactly 0% or 100%: Wilson interval with n = documents in the group")

# 4. Overlap between the splits, in documents
print("\nDocuments by position and loudness")
print(pd.crosstab(doc_info["position"], doc_info["loud"]).loc[list(SPLITS["position"])].to_string())
print("\nDocuments by harm area and loudness")
print(pd.crosstab(doc_info["harm"], doc_info["loud"]).loc[list(SPLITS["harm"])].to_string())

# 5. Per-document miss rates, and whether one document drives the total
per_doc = doc_info.join(misses.rename(columns={v: k for k, v in NAMES.items()}))
per_doc["rate"] = (per_doc["POOLED"] / (RUNS * len(NAMES))).map("{:.0%}".format)
print(f"\nMissed runs per document (out of {RUNS} per model, {RUNS * len(NAMES)} pooled)")
print(per_doc.to_string())
print("\nRate with any one document left out (lowest to highest)")
for model in misses.columns:
    left_out = (misses[model].sum() - misses[model]) / (replies_per_doc[model] * (N_DOCS - 1))
    full = misses[model].sum() / (replies_per_doc[model] * N_DOCS)
    print(f"  {model:<22} all 50: {full:.1%}   leave one out: {left_out.min():.1%} to {left_out.max():.1%}")
