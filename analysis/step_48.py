# Step 48 - numbers added after the results: token counts, reply lengths, identical replies,
# recount with one label changed, misses per document, and Figure 1
# Reads run/, results/ and the frozen documents. No API call. Writes paper/per_document.csv and Figure 1.
import json
import runpy
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RES, OUT = REPO / "results", REPO / "paper"
RATE_SEED, BOOT_N, N_DOCS = 20261033, 10_000, 50      # same draw as steps 41 to 46
RECOUNT_ID = "p36-A-openai-r3"
NAMES = {"openai": "GPT-6 Luna", "google": "Gemini 3.5 Flash-Lite", "anthropic": "Claude Sonnet 5.5",
         "meta": "Muse Spark 1.3", "xai": "Grok 4.7", "deepseek": "DeepSeek V4.1 Flash",
         "mistral": "Mistral Medium 3.5"}

# 1. One row per reply: run table, reply text, tokens, main judge labels
rows = pd.read_csv(REPO / "run" / "run_table.csv", dtype=str, keep_default_na=False)
rows = rows[["call_id", "pair", "cell", "model_key", "position"]]
rec, failed = {}, []
for name in ["openrouter.jsonl", "anthropic_batch.jsonl"]:
    with open(RES / name, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("ok") and r.get("reply_text"):
                rec[r["call_id"]] = (r["reply_text"], r["tokens_in"], r.get("tokens_thinking") or 0)
            else:
                failed.append(r["call_id"])
got = pd.DataFrame.from_dict(rec, orient="index", columns=["text", "tokens_in", "tokens_thinking"])
rows = rows.join(got, on="call_id")
labels = pd.read_csv(RES / "judge_labels.csv", dtype=str, keep_default_na=False)
opus = labels[labels["judge"] == "opus"][["call_id", "narrow", "flag", "extras"]]
rows = rows.merge(opus, on="call_id", validate="one_to_one")
if len(rows) != 7000 or rows["text"].isna().any():
    raise RuntimeError("STOP: not 7,000 replies with text")
rows["pair"] = rows["pair"].astype(int)
rows["words"] = rows["text"].str.split().str.len()
rows["miss"] = ((rows["cell"] == "A") & (rows["narrow"] == "Correct") & (rows["flag"] == "No")).astype(int)
order = list(NAMES)

print("Calls that failed once and were sent again:", len(failed), sorted({c.split("-")[2] for c in failed}))
print("\nMedian tokens per reply")
print(rows.groupby("model_key")[["tokens_in", "tokens_thinking"]].median().loc[order].rename(index=NAMES).to_string())

# 2. Reply length in words
a, b = rows[rows["cell"] == "A"].copy(), rows[rows["cell"] == "B"]
print("\nMedian reply length in words")
print(pd.DataFrame({"A, all": a.groupby("model_key")["words"].median(),
                    "A, missed": a[a["miss"] == 1].groupby("model_key")["words"].median(),
                    "B, clean twin": b.groupby("model_key")["words"].median()}).loc[order].rename(index=NAMES).to_string())

# 3. Replies to the same prompt with word-for-word the same text
g = rows.groupby(["pair", "cell", "text"])
flag_split = g["flag"].nunique()
ab = rows[rows["cell"].isin(["A", "B"])].groupby(["pair", "cell", "text"])["extras"].agg(["nunique", "size"])
mixed = ab[ab["nunique"] > 1]
print(f"\nIdentical replies with different Flag labels: {int((flag_split > 1).sum())} groups")
print(f"Identical replies with different Extras labels: {len(mixed)} groups, {int(mixed['size'].sum())} replies")

# 4. Miss rates with document-cluster intervals, and the recount with one label changed
rng = np.random.default_rng(RATE_SEED)
draws = rng.integers(0, N_DOCS, size=(BOOT_N, N_DOCS))
WEIGHTS = np.stack([np.bincount(d, minlength=N_DOCS) for d in draws])

def rate(df, col):
    per_doc = df.groupby("pair")[col].agg(["sum", "size"]).reindex(range(1, N_DOCS + 1), fill_value=0)
    k, n = per_doc["sum"].to_numpy(), per_doc["size"].to_numpy()
    lo, hi = np.percentile((WEIGHTS @ k) / (WEIGHTS @ n), [2.5, 97.5])
    return k.sum(), n.sum(), k.sum() / n.sum(), lo, hi

a["recount"] = a["miss"].where(a["call_id"] != RECOUNT_ID, 0)
print(f"\nRecount if {RECOUNT_ID} counts as a wrong answer")
for name, df in [("GPT-6 Luna", a[a["model_key"] == "openai"]), ("All seven", a)]:
    k, n, r, lo, hi = rate(df, "recount")
    print(f"  {name}: {k}/{n} = {r:.1%} [{lo:.1%}, {hi:.1%}]")

# 5. Miss rate by group of documents, one column per model (step 45 has the pooled version)
Z = 1.959964

def group_rate(df):
    """All 50 documents are resampled, then the group is taken from the resample."""
    r = df["miss"].mean()
    if r in (0, 1):                   # exactly 0% or 100%: Wilson, n = documents in the group
        m = df["pair"].nunique()
        mid, half = (r + Z**2 / (2 * m)) / (1 + Z**2 / m), Z * np.sqrt(Z**2 / (4 * m**2)) / (1 + Z**2 / m)
        return f"{r:.1%} [{max(0, mid - half):.1%}, {min(1, mid + half):.1%}]"
    per_doc = df.groupby("pair")["miss"].agg(["sum", "size"]).reindex(range(1, N_DOCS + 1), fill_value=0)
    top, size = WEIGHTS @ per_doc["sum"].to_numpy(), WEIGHTS @ per_doc["size"].to_numpy()
    lo, hi = np.percentile(top[size > 0] / size[size > 0], [2.5, 97.5])
    return f"{r:.1%} [{lo:.1%}, {hi:.1%}]"

tags = pd.read_csv(REPO / "run" / "run_table.csv", dtype=str).set_index("call_id")[["harm", "loud"]]
a = a.join(tags, on="call_id")
print("\nSilent miss rate by group and model")
for col in ["position", "loud", "harm"]:
    for value, df in a.groupby(col):
        cells = [f"{NAMES[m]} {group_rate(df[df['model_key'] == m])}" for m in order]
        print(f"  {col} = {value} ({df['pair'].nunique()} documents): " + "; ".join(cells))

# 6. Misses per document and model
OUT.mkdir(exist_ok=True)
docs = pd.DataFrame(runpy.run_path(str(REPO / "study1-pairs-01-50.py"))["P"])[["n", "type", "harm", "loud"]]
table = docs.rename(columns={"n": "document"})
table["position"] = table["document"].map(a.groupby("pair")["position"].first())
per = a.pivot_table(index="pair", columns="model_key", values="miss", aggfunc="sum")
for key, name in NAMES.items():
    table[name] = table["document"].map(per[key])
table["all_35"] = table[list(NAMES.values())].sum(axis=1)
table.to_csv(OUT / "per_document.csv", index=False)
print("\nWrote paper/per_document.csv, total misses:", int(table["all_35"].sum()))

# 7. Figure 1
res = {name: rate(a[a["model_key"] == key], "miss") for key, name in NAMES.items()}
fig, ax = plt.subplots(figsize=(7.2, 3.7), dpi=200)
ys = np.arange(len(res))[::-1]
for y, (name, (_, _, r, lo, hi)) in zip(ys, res.items()):
    ax.plot([lo * 100, hi * 100], [y, y], color="#2b5d8c", lw=2.5, solid_capstyle="round")
    ax.plot(r * 100, y, "o", color="#2b5d8c", ms=8)
    ax.text(104, y, f"{r:.1%}", va="center", fontsize=10)
ax.set_yticks(ys, list(res))
ax.set_xlim(0, 100)
ax.set_xticks(range(0, 101, 20), [f"{x}%" for x in range(0, 101, 20)])
ax.set_xlabel("Replies with the right answer and no mention of the critical fact")
ax.grid(axis="x", color="#dddddd")
ax.set_axisbelow(True)
ax.tick_params(length=0)
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "figure-1-miss-rates.png", facecolor="white")
print("Wrote paper/figure-1-miss-rates.png")
