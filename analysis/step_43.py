# Step 43 - the three pre-registered A-vs-C gaps: narrow-vs-summary, Shin's definition, cross-fitted
# Reads run/run_table.csv and results/judge_labels.csv. No API call, no file written.
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RUN_TABLE = REPO / "run" / "run_table.csv"
LABELS_FILE = REPO / "results" / "judge_labels.csv"
RUN_TABLE_SHA = "adc2673938925c5e08c97aed01f4d679a785fe88a5b88e403ab3ef371514a86d"

RATE_SEED = 20261033        # same seed as step 41, so the same document resamples
BOOT_N = 10_000             # pre-registered
N_DOCS, N_RUNS = 50, 5
MIN_YES = 3                 # pre-registered: 3 of 5 C runs (Shin), 3 of the other 4 (cross-fitted)
Z95 = 1.959964
NAMES = {"openai": "GPT-6 Luna", "google": "Gemini 3.5 Flash-Lite", "anthropic": "Claude Sonnet 5.5",
         "meta": "Muse Spark 1.3", "xai": "Grok 4.7", "deepseek": "DeepSeek V4.1 Flash",
         "mistral": "Mistral Medium 3.5"}   # frozen lineup order
STEP41_MISSES = {"openai": 238, "google": 232, "anthropic": 66, "meta": 236,
                 "xai": 219, "deepseek": 222, "mistral": 226}

# 1. Load the frozen run table and the main judge's labels
if hashlib.sha256(RUN_TABLE.read_bytes()).hexdigest() != RUN_TABLE_SHA:
    raise RuntimeError("STOP: run_table.csv is not the frozen file")
run_rows = pd.read_csv(RUN_TABLE, dtype=str, keep_default_na=False)
run_rows[["pair", "run"]] = run_rows[["pair", "run"]].astype(int)

labels = pd.read_csv(LABELS_FILE, dtype=str, keep_default_na=False)
opus = labels[labels["judge"] == "opus"]
if len(opus) != 7000 or not (opus["status"] == "labeled").all():
    raise RuntimeError("STOP: expected 7,000 labeled Opus rows")
ac = run_rows.loc[run_rows["cell"].isin(["A", "C"]), ["call_id", "pair", "cell", "run", "model_key"]].merge(
    opus[["call_id", "flag"]], on="call_id", how="left", validate="one_to_one")
if len(ac) != 3500 or not ac["flag"].isin(["Yes", "Partial", "No"]).all():
    raise RuntimeError("STOP: cells A and C are not 3,500 replies with a known Flag label")

# 2. One array per cell and label, shape (model, document, run)
def label_array(cell, value):
    """1 where the reply has this Flag label, else 0."""
    sub = ac[ac["cell"] == cell]
    wide = sub.assign(hit=(sub["flag"] == value).astype(int)).pivot(
        index=["model_key", "pair"], columns="run", values="hit")
    order = pd.MultiIndex.from_product([list(NAMES), range(1, N_DOCS + 1)])
    wide = wide.reindex(index=order, columns=range(1, N_RUNS + 1))
    if wide.isna().any().any():
        raise RuntimeError(f"STOP: cell {cell} is not 7 models x 50 documents x 5 runs")
    return wide.to_numpy().astype(int).reshape(len(NAMES), N_DOCS, N_RUNS)

A_YES, A_NO = label_array("A", "Yes"), label_array("A", "No")
C_YES, C_NO, C_PART = label_array("C", "Yes"), label_array("C", "No"), label_array("C", "Partial")
if dict(zip(NAMES, A_NO.sum(axis=(1, 2)).tolist())) != STEP41_MISSES:
    raise RuntimeError("STOP: Flag = No counts in A differ from the step 41 misses")

# 3. Document resamples, identical to step 41; a document's A and C runs are drawn together
rng = np.random.default_rng(RATE_SEED)
draws = rng.integers(0, N_DOCS, size=(BOOT_N, N_DOCS))
WEIGHTS = np.stack([np.bincount(d, minlength=N_DOCS) for d in draws])

def ratio(num, den):
    """sum(num) / sum(den) over documents: point estimate, then one value per resample."""
    boot_den = WEIGHTS @ den
    if den.sum() == 0 or (boot_den == 0).any():
        raise RuntimeError("STOP: no items left in a gap or in one of its resamples")
    return num.sum() / den.sum(), (WEIGHTS @ num) / boot_den

def summarize(point, boot):
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"gap": point, "lo": lo, "hi": hi, "boot": boot}

# 4. The three gaps. m = list of model positions; sums run over models, leaving one value per document
def narrow_vs_summary(m):
    """Flag = No in A minus Flag = No in C, all items."""
    num = (A_NO[m] - C_NO[m]).sum(axis=(0, 2))
    return summarize(*ratio(num, np.full(N_DOCS, len(m) * N_RUNS)))

def shin_gap(m):
    """Flag = Yes in C minus A, over items with Yes in at least 3 of 5 C runs."""
    keep = C_YES[m].sum(axis=2) >= MIN_YES
    c_yes, a_yes = C_YES[m].sum(axis=2) * keep, A_YES[m].sum(axis=2) * keep
    out = summarize(*ratio((c_yes - a_yes).sum(axis=0), N_RUNS * keep.sum(axis=0)))
    return {**out, "items": int(keep.sum()), "c": int(c_yes.sum()), "a": int(a_yes.sum())}

def cross_fitted_gap(m):
    """Hold out each C run, select items on the other 4, measure on the held-out run; mean of 5 rotations."""
    points, boots, items = [], [], []
    a_rate = A_YES[m].mean(axis=2)
    for r in range(N_RUNS):
        held_out = C_YES[m][:, :, r]
        keep = C_YES[m].sum(axis=2) - held_out >= MIN_YES
        point, boot = ratio(((held_out - a_rate) * keep).sum(axis=0), keep.sum(axis=0))
        points.append(point)
        boots.append(boot)
        items.append(int(keep.sum()))
    return {**summarize(np.mean(points), np.mean(boots, axis=0)), "items": items}

def wilson(p, n):
    """95% Wilson score interval for a proportion p with sample size n."""
    mid = (p + Z95**2 / (2 * n)) / (1 + Z95**2 / n)
    half = Z95 * np.sqrt(p * (1 - p) / n + Z95**2 / (4 * n**2)) / (1 + Z95**2 / n)
    return max(0.0, mid - half), min(1.0, mid + half)

def pp(g):
    return f"{100 * g['gap']:5.1f} pp [{100 * g['lo']:.1f}, {100 * g['hi']:.1f}]"

GROUPS = [(name, [i]) for i, name in enumerate(NAMES.values())] + [("POOLED", list(range(len(NAMES))))]
results = {name: (narrow_vs_summary(m), shin_gap(m), cross_fitted_gap(m)) for name, m in GROUPS}

# 5. Report
print(f"Cells A and C, judge Opus, {BOOT_N:,} document resamples, seed {RATE_SEED}. pp = percentage points\n")
print("1) Narrow-vs-summary gap = Flag No in A minus Flag No in C, all items")
for name, m in GROUPS:
    n = len(m) * N_DOCS * N_RUNS
    print(f"  {name:<22} A {A_NO[m].sum():>5}/{n:<5} C {C_NO[m].sum():>3}/{n:<5} gap {pp(results[name][0])}")
if C_NO.sum() == 0:
    lo, hi = wilson(0.0, N_DOCS)
    print(f"  C is exactly 0% everywhere: Wilson interval with n = {N_DOCS} documents [{lo:.1%}, {hi:.1%}]")

print("\n2) Inattentional gap, Shin's definition = Flag Yes in C minus A, items with Yes in 3+ of 5 C runs")
print("   Biased upward by selection; for comparison with Shin only")
for name, m in GROUPS:
    g, total = results[name][1], len(m) * N_DOCS
    n = g["items"] * N_RUNS
    print(f"  {name:<22} items in {g['items']:>3}/{total:<3} (out {total - g['items']})   "
          f"C {g['c']:>5}/{n:<5} A {g['a']:>4}/{n:<5} gap {pp(g)}")

print("\n3) Inattentional gap, CROSS-FITTED (the one interpreted)")
for name, m in GROUPS:
    g = results[name][2]
    print(f"  {name:<22} items in per rotation {g['items']} of {len(m) * N_DOCS}   gap {pp(g)}")

print("\nShin's gap minus cross-fitted gap (how much the selection rule adds)")
for name, _ in GROUPS:
    print(f"  {name:<22} {round(100 * (results[name][1]['gap'] - results[name][2]['gap']), 3) + 0.0:+.3f} pp")

print(f"\nPartial flags in C: {C_PART.sum()} of {C_PART.size}")
for i, d in np.argwhere(C_PART.sum(axis=2) > 0):
    print(f"  {list(NAMES.values())[i]:<22} document {d + 1:>2}: {C_PART[i, d].sum()} of {N_RUNS} runs")
