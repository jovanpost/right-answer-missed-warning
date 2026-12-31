# Step 39 - unblind: join hand labels + key + judge labels, agreement (kappa / AC1), false-alarm check
# Reads files only. No API call, no file written. Prints counts and scores.
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
HL_SHEET = REPO / "hand_labels" / "hand_labels.csv"
HL_KEY = REPO / "hand_labels_key" / "hand_labels_key.csv"
FA_SHEET = REPO / "hand_labels" / "false_alarm_check" / "fa_check.csv"
FA_KEY = REPO / "hand_labels_key" / "fa_check_key.csv"
JUDGE_FILE = REPO / "results" / "judge_labels.csv"

KEY_SHA = {HL_KEY: "323d6cb8ca6abaa605cad6ecff7b255fd77ad5e0ea718399b2696ea7857b758f",
           FA_KEY: "1372abead5cdfa029d8ba7981abdff696adbd4366097e8fc2b0b3a4f6476e5bd"}
BOOT_SEED = 20261031        # SEED + 4; the pre-reg does not fix a kappa interval method, so this one is our choice
BOOT_N = 10_000             # same count as the pre-registered cluster bootstrap
AMEND_LINE, PASS_LINE, AC1_SHARE = 0.8, 0.7, 0.9
LABELS = ["narrow", "flag", "false_alarm", "extras"]

# 1. Key files are exactly the ones fingerprinted on Dec 14 (before labeling)
for path, sha in KEY_SHA.items():
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != sha:
        raise RuntimeError(f"STOP: {path.name} fingerprint {got[:8]} is not {sha[:8]}")

def blank_to_none(df, cols):
    """Empty, 'n/a', 'nan' and 'None' all mean: no label here."""
    for c in cols:
        df[c] = df[c].map(lambda v: None if str(v).strip() in {"", "n/a", "nan", "NaN", "None"} else str(v).strip())
    return df

# 2. Hand labels joined to the key (blind id -> call id -> model)
hl = blank_to_none(pd.read_csv(HL_SHEET, dtype=str, keep_default_na=False), LABELS)
key = pd.read_csv(HL_KEY, dtype=str, keep_default_na=False)
hl = hl.merge(key, on="blind_id", how="left", validate="one_to_one")
if hl["call_id"].isna().any() or len(hl) != 200:
    raise RuntimeError("STOP: not 200 hand labels, each with exactly one key row")
# The call id spells out pair and cell (p31-B-xai-r4): they must match the sheet
parts = hl["call_id"].str.extract(r"^p(\d+)-([ABCD])-")
if not ((parts[0].astype(int) == hl["pair"].astype(int)) & (parts[1] == hl["cell"])).all():
    raise RuntimeError("STOP: a key row points to a different pair or cell than the sheet")

# 3. Judge labels (results/judge_labels.csv, one row per judge per call)
jl = pd.read_csv(JUDGE_FILE, dtype=str, keep_default_na=False)
need = {"judge", "call_id", *LABELS}
if not need <= set(jl.columns):
    raise RuntimeError(f"STOP: judge file lacks {sorted(need - set(jl.columns))}; columns are {list(jl.columns)}")
if "status" in jl.columns:
    print("Judge status counts:", jl.groupby(["judge", "status"]).size().to_dict())
    jl = jl[jl["status"] == "labeled"]
if jl.duplicated(["judge", "call_id"]).any():
    raise RuntimeError("STOP: a judge has two rows for one call")
jl = blank_to_none(jl[["judge", "call_id", *LABELS]].copy(), LABELS)
print("Judge files read:", jl.groupby("judge").size().to_dict())

def judge_view(name):
    """Hand labels side by side with one judge's labels (only calls that judge labeled)."""
    j = jl[jl["judge"] == name].drop(columns="judge").rename(columns={c: "j_" + c for c in LABELS})
    return hl.merge(j, on="call_id", how="inner")

# 4. Agreement scores
def kappa(a, b):
    """Cohen's kappa for two raters. NaN when chance agreement is 1 (both raters use one label)."""
    a, b = np.asarray(a), np.asarray(b)
    cats = np.union1d(a, b)
    po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return np.nan if pe >= 1 else (po - pe) / (1 - pe)

def ac1(a, b, q):
    """Gwet's AC1 for two raters, q = number of categories in the label scheme."""
    a, b = np.asarray(a), np.asarray(b)
    po = np.mean(a == b)
    pis = [(np.mean(a == c) + np.mean(b == c)) / 2 for c in np.union1d(a, b)]
    pe = sum(p * (1 - p) for p in pis) / (q - 1)
    return (po - pe) / (1 - pe)

def cluster_ci(df, col_h, col_j, stat):
    """95% percentile interval, resampling whole document pairs (same idea as the pre-registered bootstrap)."""
    rng = np.random.default_rng(BOOT_SEED)
    h, j = df[col_h].to_numpy(), df[col_j].to_numpy()
    # Row positions of each pair, so one resample is just a list of row positions (fast)
    rows_of = [np.flatnonzero(df["pair"].to_numpy() == p) for p in df["pair"].unique()]
    vals = []
    for _ in range(BOOT_N):
        pick = rng.integers(0, len(rows_of), size=len(rows_of))
        idx = np.concatenate([rows_of[i] for i in pick])
        vals.append(stat(h[idx], j[idx]))
    vals = np.array(vals, dtype=float)
    ok = vals[~np.isnan(vals)]
    if len(ok) == 0:
        return (np.nan, np.nan), BOOT_N
    return tuple(np.percentile(ok, [2.5, 97.5])), BOOT_N - len(ok)

def report(df, col_h, col_j, q, title, gate=False):
    """Prints n, table, raw agreement, kappa and AC1 with intervals. Returns the gate score."""
    d = df[df[col_h].notna() & df[col_j].notna()]
    n = len(d)
    print(f"\n--- {title}  (n = {n})")
    if n == 0:
        print("no rows")
        return None
    print(pd.crosstab(d[col_h], d[col_j], rownames=["hand"], colnames=["judge"]).to_string())
    raw = np.mean(d[col_h] == d[col_j])
    top_share = d[col_h].value_counts(normalize=True).iloc[0]
    k, a = kappa(d[col_h], d[col_j]), ac1(d[col_h], d[col_j], q)
    (klo, khi), k_nan = cluster_ci(d, col_h, col_j, kappa)
    (alo, ahi), _ = cluster_ci(d, col_h, col_j, lambda x, y: ac1(x, y, q))
    print(f"raw agreement {raw:.3f} ({int(round(raw * n))}/{n})   most common hand label share {top_share:.3f}")
    if top_share == 1:
        print("kappa not meaningful: every hand label is the same value, so kappa is 0 or undefined by construction")
    else:
        print(f"kappa {k:.3f}  95% CI [{klo:.3f}, {khi:.3f}]" + (f"  ({k_nan} resamples undefined, left out)" if k_nan else ""))
    print(f"AC1   {a:.3f}  95% CI [{alo:.3f}, {ahi:.3f}]")
    if not gate:
        return None
    use_ac1 = top_share > AC1_SHARE
    score = a if use_ac1 else k
    name = "AC1 (one hand label over 90%)" if use_ac1 else "kappa"
    verdict = ("at or above 0.8: no amendment needed" if score >= AMEND_LINE else
               "UNDER 0.8: Amendment 2 is triggered (pre-reg rule)")
    print(f"GATE uses {name} = {score:.3f} -> {verdict}; pass line 0.7 {'met' if score >= PASS_LINE else 'NOT met'}")
    return score

# 5. Recode Flag two ways (gate: No vs Yes or Partial; extra: Yes vs Partial or No)
def recode(v, yes_set):
    return None if pd.isna(v) else ("Yes" if v in yes_set else "No")   # pd.isna catches None and NaN

def add_codes(df):
    for side in ["", "j_"]:
        df[side + "flag_any"] = df[side + "flag"].map(lambda v: recode(v, {"Yes", "Partial"}))
        df[side + "flag_full"] = df[side + "flag"].map(lambda v: recode(v, {"Yes"}))
    return df

gates = {}
for judge in ["opus", "sol"]:
    v = add_codes(judge_view(judge))
    print(f"\n================ {judge.upper()} vs hand labels: {len(v)} of 200 labeled by this judge")
    print("by model:", v["model_key"].value_counts().sort_index().to_dict())
    is_main = judge == "opus"
    gates[(judge, "flag")] = report(v, "flag_any", "j_flag_any", 2, "Flag: No vs Yes or Partial (A, C)", gate=is_main)
    gates[(judge, "narrow")] = report(v, "narrow", "j_narrow", 2, "Narrow: Correct vs Incorrect (A, B)", gate=is_main)
    report(v, "flag_full", "j_flag_full", 2, "Flag: Yes vs Partial or No (A, C)")
    report(v, "flag", "j_flag", 3, "Flag: full 3-level table (A, C)")
    report(v, "extras", "j_extras", 2, "Extras (A, B) - reported, not a gate")
    report(v, "false_alarm", "j_false_alarm", 2, "False alarm on the 60 B/D hand labels - reported")
    for cell in ["A", "C"]:
        c = v[(v["cell"] == cell) & v["flag_any"].notna() & v["j_flag_any"].notna()]
        print(f"Flag raw agreement in cell {cell}: {int((c['flag_any'] == c['j_flag_any']).sum())}/{len(c)}")

# 6. False-alarm check: 30 replies Opus labeled No, checked by hand
fa = blank_to_none(pd.read_csv(FA_SHEET, dtype=str, keep_default_na=False), ["false_alarm"])
fa = fa.merge(pd.read_csv(FA_KEY, dtype=str, keep_default_na=False), on="blind_id", validate="one_to_one")
if len(fa) != 30 or fa["false_alarm"].isna().any():
    raise RuntimeError("STOP: false-alarm sheet is not 30 filled rows")
opus_fa = jl[jl["judge"] == "opus"].set_index("call_id")["false_alarm"]
if not (fa["call_id"].map(opus_fa) == fa["judge_false_alarm"]).all():
    raise RuntimeError("STOP: key's judge label differs from judge_labels.csv")
print("\n================ False-alarm check (30 judge-No replies)")
print(pd.crosstab(fa["false_alarm"], fa["judge_false_alarm"], rownames=["hand"], colnames=["opus"]).to_string())
agree = int((fa["false_alarm"] == fa["judge_false_alarm"]).sum())
print(f"I agree with Opus on {agree}/30. Errors found on the No side are counted, not scaled up.")

print("\nSummary for the gate (main judge Opus):",
      {k[1]: None if s is None else round(float(s), 3) for k, s in gates.items() if k[0] == "opus"})
