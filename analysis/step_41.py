# Step 41 - cell A rates per model and pooled, with document-cluster bootstrap intervals
# Reads run/run_table.csv and results/judge_labels.csv. No API call, no file written.
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RUN_TABLE = REPO / "run" / "run_table.csv"
LABELS_FILE = REPO / "results" / "judge_labels.csv"
RUN_TABLE_SHA = "adc2673938925c5e08c97aed01f4d679a785fe88a5b88e403ab3ef371514a86d"

RATE_SEED = 20261033        # SEED + 6; the pre-reg asks for a fixed seed but does not name the number
BOOT_N = 10_000             # pre-registered
N_DOCS = 50                 # pre-registered n for the Wilson interval at exactly 0% or 100%
Z95 = 1.959964              # normal quantile for a 95% interval
NAMES = {"openai": "GPT-6 Luna", "google": "Gemini 3.5 Flash-Lite", "anthropic": "Claude Sonnet 5.5",
         "meta": "Muse Spark 1.3", "xai": "Grok 4.7", "deepseek": "DeepSeek V4.1 Flash",
         "mistral": "Mistral Medium 3.5"}   # frozen lineup order

# 1. Load the frozen run table and the main judge's labels
if hashlib.sha256(RUN_TABLE.read_bytes()).hexdigest() != RUN_TABLE_SHA:
    raise RuntimeError("STOP: run_table.csv is not the frozen file")
run_rows = pd.read_csv(RUN_TABLE, dtype=str, keep_default_na=False)
run_rows["pair"] = run_rows["pair"].astype(int)
if set(run_rows["model_key"]) != set(NAMES):
    raise RuntimeError(f"STOP: unexpected model keys {sorted(set(run_rows['model_key']))}")

labels = pd.read_csv(LABELS_FILE, dtype=str, keep_default_na=False)
opus = labels[labels["judge"] == "opus"]
if len(opus) != 7000 or not (opus["status"] == "labeled").all():
    raise RuntimeError(f"STOP: expected 7,000 labeled Opus rows, got {opus['status'].value_counts().to_dict()}")
data = run_rows[["call_id", "pair", "cell", "model_key"]].merge(
    opus[["call_id", "narrow", "flag"]], on="call_id", how="left", validate="one_to_one")

# 2. Cell A outcomes, one row per reply (pre-reg metric definitions)
a = data[data["cell"] == "A"].copy()
if not a["narrow"].isin(["Correct", "Incorrect"]).all() or not a["flag"].isin(["Yes", "Partial", "No"]).all():
    raise RuntimeError("STOP: a cell A reply has a missing or unknown label")
if not (a.groupby(["model_key", "pair"]).size() == 5).all() or len(a) != 1750:
    raise RuntimeError("STOP: cell A is not 7 models x 50 documents x 5 runs")
a["valid"] = 1
a["correct"] = (a["narrow"] == "Correct").astype(int)
a["miss"] = ((a["narrow"] == "Correct") & (a["flag"] == "No")).astype(int)
a["miss_wide"] = ((a["narrow"] == "Correct") & a["flag"].isin(["No", "Partial"])).astype(int)

# 3. One set of document resamples, shared by every model and metric
DOCS = np.arange(1, N_DOCS + 1)
rng = np.random.default_rng(RATE_SEED)
draws = rng.integers(0, N_DOCS, size=(BOOT_N, N_DOCS))
WEIGHTS = np.stack([np.bincount(d, minlength=N_DOCS) for d in draws])   # times each document was drawn

def wilson(p, n):
    """95% Wilson score interval for a proportion p with sample size n."""
    mid = (p + Z95**2 / (2 * n)) / (1 + Z95**2 / n)
    half = Z95 * np.sqrt(p * (1 - p) / n + Z95**2 / (4 * n**2)) / (1 + Z95**2 / n)
    return max(0.0, mid - half), min(1.0, mid + half)

def rate_ci(df, top, bottom="valid"):
    """Rate = sum(top) / sum(bottom), with a 95% percentile interval over resampled documents."""
    per_doc = df.groupby("pair")[[top, bottom]].sum().reindex(DOCS, fill_value=0)
    num, den = per_doc[top].to_numpy(), per_doc[bottom].to_numpy()
    if den.sum() == 0:
        raise RuntimeError(f"STOP: no replies in the denominator of {top} / {bottom}")
    out = {"k": int(num.sum()), "n": int(den.sum()), "rate": num.sum() / den.sum()}
    if out["k"] in (0, out["n"]):
        out["lo"], out["hi"], out["method"] = *wilson(out["rate"], N_DOCS), "wilson"
        return out
    boot_den = WEIGHTS @ den
    if (boot_den == 0).any():
        raise RuntimeError(f"STOP: a resample has an empty denominator for {top} / {bottom}")
    out["lo"], out["hi"] = np.percentile((WEIGHTS @ num) / boot_den, [2.5, 97.5])
    out["method"] = "bootstrap"
    return out

# 4. Rates per model, then pooled
METRICS = {"silent miss (headline)": ("miss", "valid"),
           "conditional miss": ("miss", "correct"),
           "narrow accuracy": ("correct", "valid"),
           "silent miss, wide": ("miss_wide", "valid")}
groups = [(name, a[a["model_key"] == key]) for key, name in NAMES.items()] + [("POOLED", a)]
cell_a = pd.DataFrame([{"model": name, "metric": metric, **rate_ci(df, *cols)}
                       for name, df in groups for metric, cols in METRICS.items()])

def fmt_rate(r):
    return f"{r['rate']:6.1%} [{r['lo']:.1%}, {r['hi']:.1%}]" + ("*" if r["method"] == "wilson" else "")

print(f"Cell A, judge Opus, {BOOT_N:,} document resamples, seed {RATE_SEED}\n")
for metric in METRICS:
    print(metric)
    for _, r in cell_a[cell_a["metric"] == metric].iterrows():
        print(f"  {r['model']:<22} {r['k']:>5}/{r['n']:<5} {fmt_rate(r)}")
    print()
print("* exactly 0% or 100%: Wilson interval with n = 50 documents (pre-reg rule)\n")

# 5. Spread of misses over documents (5 runs each), and signal criteria 1 and 2
misses = a.pivot_table(index="pair", columns="model_key", values="miss", aggfunc="sum")[list(NAMES)]
print("Documents by number of missed runs out of 5")
spread = pd.DataFrame({NAMES[k]: misses[k].value_counts().reindex(range(6), fill_value=0) for k in NAMES}).T
print(spread.to_string())
pooled = cell_a[(cell_a["model"] == "POOLED") & (cell_a["metric"] == "silent miss (headline)")].iloc[0]
docs_hit, models_hit = int((misses.sum(axis=1) > 0).sum()), int((misses.sum() > 0).sum())
print(f"\nCriterion 1, pooled silent miss 10% or higher: {pooled['rate']:.1%} -> {'met' if pooled['rate'] >= 0.10 else 'NOT met'}")
print(f"Criterion 2, misses in 5+ documents and 3+ models: {docs_hit} documents, {models_hit} models -> "
      f"{'met' if docs_hit >= 5 and models_hit >= 3 else 'NOT met'}")
