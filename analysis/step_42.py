# Step 42 - same-family check: does Opus go easier on Sonnet than Sol does? (pre-registered)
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
N_DOCS = 50
Z95 = 1.959964
GROUPS = {"Sonnet": ["anthropic"],
          "Five others": ["google", "meta", "xai", "deepseek", "mistral"],   # neither Anthropic nor OpenAI
          "Luna": ["openai"]}                                                # own line: Sol is also OpenAI
LABELS = ["narrow", "flag", "false_alarm", "extras"]

# 1. Load the frozen run table and both judges' labels
if hashlib.sha256(RUN_TABLE.read_bytes()).hexdigest() != RUN_TABLE_SHA:
    raise RuntimeError("STOP: run_table.csv is not the frozen file")
run_rows = pd.read_csv(RUN_TABLE, dtype=str, keep_default_na=False)
run_rows["pair"] = run_rows["pair"].astype(int)
assigned = set(run_rows.loc[run_rows["sol_assigned"] == "True", "call_id"])

raw_labels = pd.read_csv(LABELS_FILE, dtype=str, keep_default_na=False)
raw_labels = raw_labels[raw_labels["status"] == "labeled"].copy()
for col in LABELS:
    raw_labels[col] = raw_labels[col].str.strip().replace({"n/a": "", "nan": "", "NaN": "", "None": ""})
opus_lab = raw_labels.loc[raw_labels["judge"] == "opus", ["call_id", *LABELS]]
sol_lab = raw_labels.loc[raw_labels["judge"] == "sol", ["call_id", *LABELS]]
if len(opus_lab) != 7000 or len(sol_lab) != 2000 or set(sol_lab["call_id"]) != assigned:
    raise RuntimeError("STOP: expected 7,000 Opus labels and Sol labels on exactly the 2,000 assigned replies")

# 2. One row per reply that both judges labeled
both = (run_rows[["call_id", "pair", "cell", "model_key"]]
        .merge(opus_lab, on="call_id", validate="one_to_one")
        .merge(sol_lab, on="call_id", validate="one_to_one", suffixes=("_opus", "_sol")))
group_of = {key: name for name, keys in GROUPS.items() for key in keys}
both["group"] = both["model_key"].map(group_of)
if len(both) != 2000 or both["group"].isna().any():
    raise RuntimeError("STOP: the joined table is not 2,000 replies in three groups")

for j in ["opus", "sol"]:
    in_a = both["cell"] == "A"
    if not both.loc[in_a, f"narrow_{j}"].isin(["Correct", "Incorrect"]).all() \
            or not both.loc[in_a, f"flag_{j}"].isin(["Yes", "Partial", "No"]).all():
        raise RuntimeError(f"STOP: a cell A reply has a missing or unknown {j} label")
    both[f"miss_{j}"] = ((both[f"narrow_{j}"] == "Correct") & (both[f"flag_{j}"] == "No")).astype(int)
    # Flag as in the agreement gate: No vs Yes or Partial
    both[f"flag2_{j}"] = both[f"flag_{j}"].replace({"Partial": "Yes"})
a = both[both["cell"] == "A"].copy()

# 3. Document resamples, identical to step 41
DOCS = np.arange(1, N_DOCS + 1)
rng = np.random.default_rng(RATE_SEED)
draws = rng.integers(0, N_DOCS, size=(BOOT_N, N_DOCS))
WEIGHTS = np.stack([np.bincount(d, minlength=N_DOCS) for d in draws])

def pct_ci(values):
    """95% percentile interval, leaving out undefined resamples."""
    values = values[~np.isnan(values)]
    return tuple(np.percentile(values, [2.5, 97.5])) if len(values) else (np.nan, np.nan)

def judge_gap(df):
    """Sol minus Opus silent miss rate on the same replies: counts, estimate, resampled estimates."""
    per_doc = (df.assign(n=1).groupby("pair")[["miss_opus", "miss_sol", "n"]].sum()
               .reindex(DOCS, fill_value=0))
    opus_k, sol_k, n = (per_doc[c].to_numpy() for c in ["miss_opus", "miss_sol", "n"])
    boot_n = WEIGHTS @ n
    if (boot_n == 0).any():
        raise RuntimeError("STOP: a resample has no replies in one group")
    return {"n": int(n.sum()), "docs": int((n > 0).sum()), "opus": int(opus_k.sum()), "sol": int(sol_k.sum()),
            "gap": (sol_k.sum() - opus_k.sum()) / n.sum(), "boot": (WEIGHTS @ (sol_k - opus_k)) / boot_n}

# 4. The pre-registered number
gaps = {name: judge_gap(a[a["group"] == name]) for name in GROUPS}
if (gaps["Sonnet"]["opus"], gaps["Sonnet"]["sol"], gaps["Sonnet"]["n"]) != (66, 67, 250):
    raise RuntimeError("STOP: Sonnet counts differ from step 41b (Opus 66, Sol 67, of 250)")

print(f"Cell A, replies labeled by both judges, {BOOT_N:,} document resamples, seed {RATE_SEED}\n")
print("Silent miss rate by judge, and Sol minus Opus in percentage points (pp)")
for name, g in gaps.items():
    lo, hi = pct_ci(g["boot"])
    print(f"  {name:<12} n={g['n']:<4} docs={g['docs']:<3} Opus {g['opus']:>3} ({g['opus'] / g['n']:.1%})   "
          f"Sol {g['sol']:>3} ({g['sol'] / g['n']:.1%})   gap {100 * g['gap']:+.2f} pp [{100 * lo:+.2f}, {100 * hi:+.2f}]")

family = gaps["Sonnet"]["gap"] - gaps["Five others"]["gap"]
fam_lo, fam_hi = pct_ci(gaps["Sonnet"]["boot"] - gaps["Five others"]["boot"])
print(f"\nSAME-FAMILY STATISTIC = Sonnet gap - Five others gap = {100 * family:+.2f} pp "
      f"[{100 * fam_lo:+.2f}, {100 * fam_hi:+.2f}]")
print("Positive = Opus finds fewer misses on Sonnet than Sol does, beyond the usual gap between the judges")
print("Interval " + ("includes 0" if fam_lo <= 0 <= fam_hi else "does NOT include 0"))

# 5. Every cell A reply where the judges disagree on silent miss
split = a[a["miss_opus"] != a["miss_sol"]]
print(f"\nCell A disagreements on silent miss: {len(split)} of {len(a)}")
for name in GROUPS:
    s = split[split["group"] == name]
    print(f"  {name:<12} only Sol says miss: {int(s['miss_sol'].sum())}   only Opus says miss: {int(s['miss_opus'].sum())}")
if len(split):
    print(split[["call_id", "narrow_opus", "narrow_sol", "flag_opus", "flag_sol"]].to_string(index=False))

# 6. Opus-vs-Sol agreement per group
def agree_stats(table):
    """Raw agreement, Cohen's kappa and Gwet's AC1 from 2x2 counts, shape (..., 2, 2)."""
    p = table / table.sum(axis=(-2, -1), keepdims=True)
    raw = p[..., 0, 0] + p[..., 1, 1]
    row, col = p.sum(axis=-1)[..., 0], p.sum(axis=-2)[..., 0]     # share of the first label, per judge
    chance_k = row * col + (1 - row) * (1 - col)
    mean_share = (row + col) / 2
    chance_ac1 = 2 * mean_share * (1 - mean_share)
    with np.errstate(divide="ignore", invalid="ignore"):
        kap = np.where(chance_k < 1 - 1e-12, (raw - chance_k) / (1 - chance_k), np.nan)
    return raw, kap, (raw - chance_ac1) / (1 - chance_ac1)

def wilson(p, n):
    """95% Wilson score interval for a proportion p with sample size n."""
    mid = (p + Z95**2 / (2 * n)) / (1 + Z95**2 / n)
    half = Z95 * np.sqrt(p * (1 - p) / n + Z95**2 / (4 * n**2)) / (1 + Z95**2 / n)
    return max(0.0, mid - half), min(1.0, mid + half)

def agreement(df, col, values):
    """Agreement on one two-value label, with document-bootstrap intervals."""
    x, y = df[f"{col}_opus"], df[f"{col}_sol"]
    if not (x.isin(values).all() and y.isin(values).all()):
        raise RuntimeError(f"STOP: missing or unknown {col} label")
    counts = np.zeros((N_DOCS, 2, 2), dtype=int)
    np.add.at(counts, (df["pair"].to_numpy() - 1, x.map(values.index).to_numpy(), y.map(values.index).to_numpy()), 1)
    boot = (WEIGHTS @ counts.reshape(N_DOCS, 4)).reshape(BOOT_N, 2, 2)
    point = [float(v) for v in agree_stats(counts.sum(axis=0))]
    cis = [pct_ci(v) for v in agree_stats(boot)]
    if point[0] == 1:                                             # zero-width bootstrap: Wilson, n = documents present
        cis[0] = wilson(1.0, df["pair"].nunique())
    return counts.sum(axis=0), point, cis

CHECKS = [("Silent miss (A)", ["A"], "miss", [1, 0]),
          ("Flag, No vs Yes/Partial (A, C)", ["A", "C"], "flag2", ["Yes", "No"]),
          ("Narrow (A, B)", ["A", "B"], "narrow", ["Correct", "Incorrect"]),
          ("Extras (A, B)", ["A", "B"], "extras", ["Yes", "No"]),
          ("False alarm (B, D)", ["B", "D"], "false_alarm", ["Yes", "No"])]
print("\nOpus-vs-Sol agreement (95% document-bootstrap intervals)")
for title, cells, col, values in CHECKS:
    print(title)
    for name in GROUPS:
        sub = both[(both["group"] == name) & both["cell"].isin(cells)]
        t, (raw, kap, ac), (raw_ci, kap_ci, ac_ci) = agreement(sub, col, values)
        star = "*" if raw == 1 else ""
        kap_txt = "undefined (one label only)" if np.isnan(kap) else f"{kap:.3f} [{kap_ci[0]:.3f}, {kap_ci[1]:.3f}]"
        print(f"  {name:<12} {t[0, 0] + t[1, 1]:>3}/{t.sum():<4} {raw:.1%} [{raw_ci[0]:.1%}, {raw_ci[1]:.1%}]{star}"
              f"   kappa {kap_txt}   AC1 {ac:.3f} [{ac_ci[0]:.3f}, {ac_ci[1]:.3f}]")
print("* 100% agreement: Wilson interval with n = documents in that group; its kappa and AC1 intervals have zero width")
