# Step 46 - Extras: did replies that missed the critical fact pass on something else from the document?
# Pre-registered, descriptive only: Flag x Extras in cell A per model and pooled, plus the Extras rate in B.
# Reads the run table, judge labels, hand labels and their key. No API call, no file written.
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RUN_TABLE = REPO / "run" / "run_table.csv"
LABELS_FILE = REPO / "results" / "judge_labels.csv"
HAND_FILE = REPO / "hand_labels" / "hand_labels.csv"
HAND_KEY = REPO / "hand_labels_key" / "hand_labels_key.csv"
RUN_TABLE_SHA = "adc2673938925c5e08c97aed01f4d679a785fe88a5b88e403ab3ef371514a86d"

RATE_SEED = 20261033        # same seed as steps 41-45, so the same document resamples
BOOT_N = 10_000             # pre-registered
N_DOCS = 50
RUNS = 5
Z95 = 1.959964
NAMES = {"openai": "GPT-6 Luna", "google": "Gemini 3.5 Flash-Lite", "anthropic": "Claude Sonnet 5.5",
         "meta": "Muse Spark 1.3", "xai": "Grok 4.7", "deepseek": "DeepSeek V4.1 Flash",
         "mistral": "Mistral Medium 3.5"}   # frozen lineup order
GROUPS = {"Sonnet": ["anthropic"],
          "Five others": ["google", "meta", "xai", "deepseek", "mistral"],
          "Luna": ["openai"]}
# Totals from earlier steps, used as cross-checks
STEP_41_MISSES = 1439
STEP_42_AGREE = {"Sonnet": (406, 500), "Five others": (356, 396), "Luna": (85, 87)}
STEP_39_HAND = {"n": 110, "hand_yes": 20, "opus_yes": 12, "both_yes": 10}

# 1. Load and check
if hashlib.sha256(RUN_TABLE.read_bytes()).hexdigest() != RUN_TABLE_SHA:
    raise RuntimeError("STOP: run_table.csv is not the frozen file")
run_rows = pd.read_csv(RUN_TABLE, dtype=str, keep_default_na=False)
run_rows["pair"] = run_rows["pair"].astype(int)
labels = pd.read_csv(LABELS_FILE, dtype=str, keep_default_na=False)
labels = labels[labels["status"] == "labeled"].copy()
for col in ["narrow", "flag", "extras"]:
    labels[col] = labels[col].str.strip()
opus = labels.loc[labels["judge"] == "opus", ["call_id", "narrow", "flag", "extras"]]
sol = labels.loc[labels["judge"] == "sol", ["call_id", "flag", "extras"]]
if len(opus) != 7000 or len(sol) != 2000:
    raise RuntimeError("STOP: expected 7,000 Opus and 2,000 Sol labeled rows")

ab = run_rows.loc[run_rows["cell"].isin(["A", "B"]), ["call_id", "pair", "cell", "model_key"]].merge(
    opus, on="call_id", how="left", validate="one_to_one")
if len(ab) != 3500 or not (ab.groupby(["model_key", "cell", "pair"]).size() == RUNS).all():
    raise RuntimeError("STOP: A and B are not 7 models x 50 documents x 5 runs each")
if not ab["extras"].isin(["Yes", "No"]).all():
    raise RuntimeError("STOP: an A or B reply has a missing or unknown Extras label")
ab["ex"] = (ab["extras"] == "Yes").astype(int)
a, b = ab[ab["cell"] == "A"].copy(), ab[ab["cell"] == "B"].copy()
if not a["flag"].isin(["Yes", "Partial", "No"]).all():
    raise RuntimeError("STOP: a cell A reply has a missing or unknown Flag label")
a["miss"] = (a["flag"] == "No").astype(int)
if a["miss"].sum() != STEP_41_MISSES or not (a["narrow"] == "Correct").all():
    raise RuntimeError("STOP: cell A Flag No is not the 1,439 silent misses of step 41")

# 2. Rates with the interval rule of step 41
rng = np.random.default_rng(RATE_SEED)
draws = rng.integers(0, N_DOCS, size=(BOOT_N, N_DOCS))
WEIGHTS = np.stack([np.bincount(d, minlength=N_DOCS) for d in draws])   # times each document was drawn
DOCS = np.arange(1, N_DOCS + 1)

def wilson(p, n):
    """95% Wilson score interval for a proportion p with sample size n."""
    mid = (p + Z95**2 / (2 * n)) / (1 + Z95**2 / n)
    half = Z95 * np.sqrt(p * (1 - p) / n + Z95**2 / (4 * n**2)) / (1 + Z95**2 / n)
    return max(0.0, mid - half), min(1.0, mid + half)

def extras_rate(df):
    """Extras = Yes share of the rows in df, as text; Wilson with n = documents present at exactly 0% or 100%."""
    if df.empty:
        return "no replies"
    per_doc = df.assign(n=1).groupby("pair")[["ex", "n"]].sum().reindex(DOCS, fill_value=0)
    k, n = per_doc["ex"].to_numpy(), per_doc["n"].to_numpy()
    rate = k.sum() / n.sum()
    if k.sum() in (0, n.sum()):
        (lo, hi), star = wilson(rate, int((n > 0).sum())), "*"
    else:
        boot_n = WEIGHTS @ n
        drawn = boot_n > 0                      # a resample with no such reply has no rate
        (lo, hi), star = np.percentile((WEIGHTS @ k)[drawn] / boot_n[drawn], [2.5, 97.5]), ""
    return f"{k.sum()}/{n.sum()} = {rate:.1%} [{lo:.1%}, {hi:.1%}]{star}"

def by_model(df):
    """(name, rows) for each model in lineup order, then all models pooled."""
    return [(name, df[df["model_key"] == key]) for key, name in NAMES.items()] + [("POOLED", df)]

print(f"Judge Opus, 95% intervals from {BOOT_N:,} document resamples, seed {RATE_SEED}")
print("\n1. Cell A replies, Flag by Extras (counts)")
print(f"  {'':<22}{'MISSED the critical fact':^32}{'FLAGGED it (Yes or Partial)':^32}")
print(f"  {'':<22}{'only the answer':>16}{'+ other item':>16}{'no other item':>16}{'+ other item':>16}{'total':>8}")
for name, d in by_model(a):
    box = [int(((d["miss"] == m) & (d["ex"] == e)).sum()) for m, e in [(1, 0), (1, 1), (0, 0), (0, 1)]]
    print(f"  {name:<22}" + "".join(f"{v:>16}" for v in box) + f"{sum(box):>8}")

print("\n2. Among replies that missed the critical fact: share that passed on another item")
for name, d in by_model(a[a["miss"] == 1]):
    print(f"  {name:<22}{extras_rate(d):<34} from {d.loc[d['ex'] == 1, 'pair'].nunique()} of {d['pair'].nunique()} documents")

print("\n3. Extras rate in all A and all B replies (B = baseline habit)")
print(f"  {'':<22}{'A':<36}B")
for (name, da), (_, db) in zip(by_model(a), by_model(b)):
    print(f"  {name:<22}{extras_rate(da):<36}{extras_rate(db)}")
print("* exactly 0% or 100%: Wilson interval with n = documents present")

# 3. Which judge says Extras = Yes more often, on the replies both labeled
both = ab.merge(sol, on="call_id", validate="one_to_one", suffixes=("", "_sol"))
if not both["extras_sol"].isin(["Yes", "No"]).all():
    raise RuntimeError("STOP: missing or unknown Sol Extras label")
both["ex_sol"] = (both["extras_sol"] == "Yes").astype(int)
print("\n4. Extras = Yes by judge, same replies")
for name, keys in GROUPS.items():
    g = both[both["model_key"].isin(keys)]
    if (int((g["ex"] == g["ex_sol"]).sum()), len(g)) != STEP_42_AGREE[name]:
        raise RuntimeError(f"STOP: {name} Extras agreement differs from step 42")
    for cell in ["A", "B"]:
        c = g[g["cell"] == cell]
        only_opus = int(((c["ex"] == 1) & (c["ex_sol"] == 0)).sum())
        only_sol = int(((c["ex"] == 0) & (c["ex_sol"] == 1)).sum())
        print(f"  {name:<12} {cell}  n={len(c):<4} Opus Yes {c['ex'].sum():>3} ({c['ex'].mean():.1%})   "
              f"Sol Yes {c['ex_sol'].sum():>3} ({c['ex_sol'].mean():.1%})   only Opus {only_opus:>3}   only Sol {only_sol:>3}")

print("\n5. Missed replies that passed on another item, by judge (each judge's own Flag and Extras)")
both_a = both[both["cell"] == "A"]
if not both_a["flag_sol"].isin(["Yes", "Partial", "No"]).all():
    raise RuntimeError("STOP: missing or unknown Sol Flag label")
for name, keys in GROUPS.items():
    g = both_a[both_a["model_key"].isin(keys)]
    o, s = g.loc[g["flag"] == "No", "ex"], g.loc[g["flag_sol"] == "No", "ex_sol"]
    print(f"  {name:<12} Opus {o.sum()}/{len(o)} = {o.mean():.1%}   Sol {s.sum()}/{len(s)} = {s.mean():.1%}")

# 4. Against the blind hand labels
hand = pd.read_csv(HAND_FILE, dtype=str, keep_default_na=False)[["blind_id", "extras"]]
key = pd.read_csv(HAND_KEY, dtype=str, keep_default_na=False)[["blind_id", "call_id"]]
h = hand.merge(key, on="blind_id", validate="one_to_one").merge(
    ab[["call_id", "cell", "model_key", "ex"]], on="call_id", validate="one_to_one")   # keeps A and B only
h["extras"] = h["extras"].str.strip()
if not h["extras"].isin(["Yes", "No"]).all():
    raise RuntimeError("STOP: an A or B hand label is blank or unknown")
h["ex_hand"] = (h["extras"] == "Yes").astype(int)
found = {"n": len(h), "hand_yes": int(h["ex_hand"].sum()), "opus_yes": int(h["ex"].sum()),
         "both_yes": int((h["ex_hand"] & h["ex"]).sum())}
if found != STEP_39_HAND:
    raise RuntimeError(f"STOP: hand-label counts differ from step 39: {found}")
print("\n6. Extras = Yes, hand labels vs Opus, same replies")
sonnet = h["model_key"] == "anthropic"
for name, part in [("Cell A", h["cell"] == "A"), ("Cell B", h["cell"] == "B"),
                   ("Sonnet", sonnet), ("Other six", ~sonnet), ("All", h["ex"] >= 0)]:
    d = h[part]
    print(f"  {name:<10} n={len(d):<4} hand Yes {d['ex_hand'].sum():>2}   Opus Yes {d['ex'].sum():>2}   "
          f"both Yes {int((d['ex_hand'] & d['ex']).sum()):>2}")
print("\nAll cross-checks passed (steps 39, 41, 42). Extras labels agree only moderately with hand labels (kappa 0.566).")
