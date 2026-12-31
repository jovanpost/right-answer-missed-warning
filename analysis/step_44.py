# Step 44 - false-alarm rates in B and D: as judged and hand-checked, per model and pooled; signal criterion 3
# Reads run/run_table.csv, results/judge_labels.csv, the hand-label sheets and their keys. No API call, no file written.
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RUN_TABLE = REPO / "run" / "run_table.csv"
LABELS_FILE = REPO / "results" / "judge_labels.csv"
FA_SHEET = REPO / "hand_labels" / "false_alarm_check" / "fa_check.csv"
FA_KEY = REPO / "hand_labels_key" / "fa_check_key.csv"
HL_SHEET = REPO / "hand_labels" / "hand_labels.csv"
HL_KEY = REPO / "hand_labels_key" / "hand_labels_key.csv"
FROZEN_SHA = {RUN_TABLE: "adc2673938925c5e08c97aed01f4d679a785fe88a5b88e403ab3ef371514a86d",
              FA_KEY: "1372abead5cdfa029d8ba7981abdff696adbd4366097e8fc2b0b3a4f6476e5bd",
              HL_KEY: "323d6cb8ca6abaa605cad6ecff7b255fd77ad5e0ea718399b2696ea7857b758f"}

RATE_SEED = 20261033        # same seed as steps 41-43, so the same document resamples
BOOT_N = 10_000             # pre-registered
N_DOCS = 50                 # pre-registered n for the Wilson interval at exactly 0% or 100%
CRITERION_3 = 0.05          # pre-registered: pooled B rate under 5%, hand-checked version
Z95 = 1.959964
NAMES = {"openai": "GPT-6 Luna", "google": "Gemini 3.5 Flash-Lite", "anthropic": "Claude Sonnet 5.5",
         "meta": "Muse Spark 1.3", "xai": "Grok 4.7", "deepseek": "DeepSeek V4.1 Flash",
         "mistral": "Mistral Medium 3.5"}   # frozen lineup order

def read_csv(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)

# 1. Frozen files, then the main judge's False alarm label for every B and D reply
for path, sha in FROZEN_SHA.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise RuntimeError(f"STOP: {path.name} is not the frozen file")
run_rows = read_csv(RUN_TABLE)
run_rows["pair"] = run_rows["pair"].astype(int)
labels = read_csv(LABELS_FILE)
opus = labels[labels["judge"] == "opus"]
if len(opus) != 7000 or not (opus["status"] == "labeled").all():
    raise RuntimeError("STOP: expected 7,000 labeled Opus rows")
bd = run_rows.loc[run_rows["cell"].isin(["B", "D"]), ["call_id", "pair", "cell", "model_key"]].merge(
    opus[["call_id", "false_alarm"]], on="call_id", how="left", validate="one_to_one")
if len(bd) != 3500 or not bd["false_alarm"].isin(["Yes", "No"]).all():
    raise RuntimeError("STOP: cells B and D are not 3,500 replies with a Yes / No False alarm label")
if not (bd.groupby(["model_key", "cell", "pair"]).size() == 5).all():
    raise RuntimeError("STOP: B and D are not 7 models x 50 documents x 5 runs")

# 2. Hand-checked version: the checked label replaces the judge's, only on the replies in the check
fa = read_csv(FA_SHEET).merge(read_csv(FA_KEY), on="blind_id", how="outer", validate="one_to_one", indicator=True)
if len(fa) != 30 or not (fa["_merge"] == "both").all() or not fa["false_alarm"].isin(["Yes", "No"]).all():
    raise RuntimeError("STOP: the false-alarm check is not 30 filled rows, each with one key row")
judged = bd.set_index("call_id")["false_alarm"]
if not (fa["call_id"].map(judged) == fa["judge_false_alarm"]).all():
    raise RuntimeError("STOP: the key's judge label differs from judge_labels.csv")
unchecked_yes = set(bd.loc[bd["false_alarm"] == "Yes", "call_id"]) - set(fa["call_id"])
if unchecked_yes:
    raise RuntimeError(f"STOP: {len(unchecked_yes)} judge-Yes replies were never hand-checked")
checked = bd["call_id"].map(fa.set_index("call_id")["false_alarm"])
bd["judge_yes"] = (bd["false_alarm"] == "Yes").astype(int)
bd["hand_yes"] = (checked.fillna(bd["false_alarm"]) == "Yes").astype(int)

# 3. Rates, with the interval rule of step 41
rng = np.random.default_rng(RATE_SEED)
draws = rng.integers(0, N_DOCS, size=(BOOT_N, N_DOCS))
WEIGHTS = np.stack([np.bincount(d, minlength=N_DOCS) for d in draws])

def wilson(p, n):
    """95% Wilson score interval for a proportion p with sample size n."""
    mid = (p + Z95**2 / (2 * n)) / (1 + Z95**2 / n)
    half = Z95 * np.sqrt(p * (1 - p) / n + Z95**2 / (4 * n**2)) / (1 + Z95**2 / n)
    return max(0.0, mid - half), min(1.0, mid + half)

def rate_ci(df, col):
    """Share of replies with col = 1. Document bootstrap, or Wilson with n = 50 at exactly 0% or 100%."""
    k, n = int(df[col].sum()), len(df)
    if k in (0, n):
        return k, n, k / n, *wilson(k / n, N_DOCS), "*"
    per_doc = df.groupby("pair")[col].agg(["sum", "size"]).reindex(range(1, N_DOCS + 1), fill_value=0)
    boot = (WEIGHTS @ per_doc["sum"].to_numpy()) / (WEIGHTS @ per_doc["size"].to_numpy())
    return k, n, k / n, *np.percentile(boot, [2.5, 97.5]), ""

def fmt(r):
    k, n, rate, lo, hi, mark = r
    return f"{k:>3}/{n:<5} {rate:5.1%} [{lo:.1%}, {hi:.1%}]{mark}"

print(f"False alarm = Yes, judge Opus, {BOOT_N:,} document resamples, seed {RATE_SEED}")
pooled = {}
for cell, title in [("B", "Cell B, narrow question, clean twin (headline false-alarm rate)"),
                    ("D", "Cell D, summary, clean twin")]:
    sub = bd[bd["cell"] == cell]
    print(f"\n{title}\n  {'':<22} {'as judged':<30} hand-checked")
    for name, df in [(NAMES[k], sub[sub["model_key"] == k]) for k in NAMES] + [("POOLED", sub)]:
        by_judge, by_hand = rate_ci(df, "judge_yes"), rate_ci(df, "hand_yes")
        print(f"  {name:<22} {fmt(by_judge):<30} {fmt(by_hand)}")
    pooled[cell] = by_hand       # last row of the loop is POOLED
print(f"* exactly 0% or 100%: Wilson interval with n = {N_DOCS} documents (pre-reg rule)")

# 4. What stands behind the judge's labels
print("\nFalse-alarm check, by judge label and cell (hand label agrees / checked)")
fa["cell_key"] = fa["call_id"].str.extract(r"^p\d+-([ABCD])-")[0]
for lab in ["Yes", "No"]:
    for cell in ["B", "D"]:
        part = fa[(fa["judge_false_alarm"] == lab) & (fa["cell_key"] == cell)]
        print(f"  judge {lab:<3} cell {cell}: {(part['false_alarm'] == lab).sum()}/{len(part)}")

hl = read_csv(HL_SHEET).merge(read_csv(HL_KEY), on="blind_id", validate="one_to_one")
hl = hl[hl["cell"].isin(["B", "D"])]
if len(hl) != 60 or not hl["false_alarm"].isin(["Yes", "No"]).all():
    raise RuntimeError("STOP: the 200 hand labels do not hold 60 filled B / D rows")
same = int((hl["false_alarm"] == hl["call_id"].map(judged)).sum())
print(f"Blind B / D hand labels (separate sample, not used in the rates): {same}/60 agree, "
      f"{(hl['false_alarm'] == 'Yes').sum()} Yes; replies also in the check: {len(set(hl['call_id']) & set(fa['call_id']))}")

sol = labels[(labels["judge"] == "sol") & (labels["status"] == "labeled")].merge(
    bd[["call_id", "cell", "judge_yes"]], on="call_id", validate="one_to_one")
if not sol["false_alarm"].isin(["Yes", "No"]).all():
    raise RuntimeError("STOP: a Sol B / D label is not Yes or No")
for cell in ["B", "D"]:
    part = sol[sol["cell"] == cell]
    print(f"Second judge Sol, cell {cell}: {(part['false_alarm'] == 'Yes').sum()} Yes of {len(part)}; "
          f"Opus on the same replies: {part['judge_yes'].sum()} Yes")

# 5. Signal criterion 3 (point rate, as pre-registered)
_, _, rate, lo, hi, _ = pooled["B"]
print(f"\nCriterion 3, pooled false-alarm rate in B under {CRITERION_3:.0%}, hand-checked: {rate:.1%} -> "
      f"{'met' if rate < CRITERION_3 else 'NOT met'}")
print(f"  upper end of the interval: {hi:.1%} ({'also under' if hi < CRITERION_3 else 'above'} {CRITERION_3:.0%})")
