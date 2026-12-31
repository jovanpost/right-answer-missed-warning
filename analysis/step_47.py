# Step 47 - Amendment 1: where the warning appears in the reply, and its formatting (exploratory)
# Cells A and C, replies the main judge (Opus) labeled Flag Yes or Partial. No tests, no pass line, no model ranking.
# Reads the ledgers, judge labels and spot-check sheet from disk. No API call. Writes one figure file.
import hashlib
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RUN_TABLE = REPO / "run" / "run_table.csv"
RESULTS = REPO / "results"
LEDGERS = [RESULTS / "openrouter.jsonl", RESULTS / "anthropic_batch.jsonl"]
SPOT_FILE = RESULTS / "amendment1_spot_check" / "spot_check.csv"
FIG_FILE = RESULTS / "amendment1_position" / "relative_position.png"
RUN_TABLE_SHA = "adc2673938925c5e08c97aed01f4d679a785fe88a5b88e403ab3ef371514a86d"
Z95 = 1.959964
JITTER_SEED = 20261034      # vertical scatter of the dots in the figure only
NAMES = {"openai": "GPT-6 Luna", "google": "Gemini 3.5 Flash-Lite", "anthropic": "Claude Sonnet 5.5",
         "meta": "Muse Spark 1.3", "xai": "Grok 4.7", "deepseek": "DeepSeek V4.1 Flash",
         "mistral": "Mistral Medium 3.5"}   # frozen lineup order
CELLS = {"A": "Cell A (narrow question)", "C": "Cell C (summary)"}
# Totals from step 40, used as cross-checks
STEP_40 = {"flagged_A": 311, "flagged_C": 1750, "exact": 1323, "cleaned": 610, "not_located": 128, "not_located_C": 110}
STEP_40_SPOT = {"Yes": 17, "No": 13}

# ---- 1. Locate the quote: same code as step 40 (Amendment 1, points 2 and 3) ----
CURLY = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})
MD = re.compile(r"[*_#`>]")

def clean_word(w):
    """Lower case, straight quotes, markdown symbols removed."""
    return MD.sub("", w.translate(CURLY).lower())

def reply_words(text):
    """Words left after clean-up, each with its offsets in the original text."""
    out = []
    for hit in re.finditer(r"\S+", text):
        c = clean_word(hit.group())
        if c:
            out.append({"clean": c, "start": hit.start(), "end": hit.end()})
    return out

def locate(reply, quote):
    """(method, index of the quote's first word, all words); index None = not located. Exact match, then cleaned."""
    words = reply_words(reply)
    if not quote.strip() or not words:
        return None, None, words
    pos = reply.find(quote)
    if pos >= 0:
        return "exact", next((k for k, w in enumerate(words) if w["end"] > pos), None), words
    starts, off = [], 0
    for w in words:
        starts.append(off)
        off += len(w["clean"]) + 1
    needle = " ".join(c for c in (clean_word(t) for t in quote.split()) if c)
    p = " ".join(w["clean"] for w in words).find(needle) if needle else -1
    return ("cleaned", max(k for k, s in enumerate(starts) if s <= p), words) if p >= 0 else (None, None, words)

# ---- 2. Formatting of one word, from the original markdown (Amendment 1, point 5) ----
HEADING = re.compile(r" {0,3}#+ ")
LIST_ITEM = re.compile(r" {0,3}(?:[-*+]|\d+[.)]) ")
DEEP_ITEM = re.compile(r"(?: {4,}| {0,3}\t)\s*(?:[-*+]|\d+[.)]) ")      # indented past the 3-space limit
# A marker opens only before a non-space and closes only after one, inside one paragraph or list item
BOLD = re.compile(r"(?<!\\)\*\*(?=\S)(.+?)(?<=[^\s\\])\*\*|(?<![\w\\])__(?=\S)(.+?)(?<=[^\s\\])__(?!\w)", re.S)
BLOCK_BREAK = re.compile(r"\n[ \t]*\n|\n(?=[ \t]*(?:#+ |[-*+] |\d+[.)] ))")

def bold_spans(text):
    """(start, end) offsets of the text between paired ** or __ markers."""
    spans, start = [], 0
    for cut in [b.start() for b in BLOCK_BREAK.finditer(text)] + [len(text)]:
        for b in BOLD.finditer(text, start, cut):
            spans.append(b.span(1) if b.group(1) is not None else b.span(2))
        start = cut
    return spans

def formatting(text, word):
    """in_bold, in_heading, in_list_item for one word, plus whether its list marker is indented too far to count."""
    token = text[word["start"]:word["end"]]
    first = re.search(r"[^\W_]", token)                        # first letter or digit, past any ** or quote mark
    at = word["start"] + (first.start() if first else 0)
    line = text[text.rfind("\n", 0, word["start"]) + 1:].split("\n", 1)[0]
    return {"in_bold": any(s <= at < e for s, e in bold_spans(text)),
            "in_heading": bool(HEADING.match(line)),
            "in_list_item": bool(LIST_ITEM.match(line)),
            "deep_item": bool(DEEP_ITEM.match(line))}

def fmt_at(text, quote):
    _, i, words = locate(text, quote)
    f = formatting(text, words[i])
    return i, f["in_bold"], f["in_heading"], f["in_list_item"]

_r = ("## Your **answer**\nIt is 52.\n\n**Important:** the \u201cwarranty\u201d ends.\n- **Pay** by May\n"
      "2) __Call__ now\n    - deep one\nA ** loose mark\n\n**two\nlines** end")
assert fmt_at(_r, "Your") == (0, False, True, False) and fmt_at(_r, "answer") == (1, True, True, False)
assert fmt_at(_r, "**Important:** the") == (5, True, False, False)
assert fmt_at(_r, 'the "warranty" ends') == (6, False, False, False)
assert fmt_at(_r, "Pay") == (10, True, False, True) and fmt_at(_r, "by May") == (11, False, False, True)
assert fmt_at(_r, "Call now") == (14, True, False, True) and fmt_at(_r, "deep one") == (17, False, False, False)
assert fmt_at(_r, "loose") == (20, False, False, False) and fmt_at(_r, "lines") == (23, True, False, False)
assert locate(_r, "not in there")[1] is None and locate(_r, "")[1] is None
print("Self-test OK")

# ---- 3. Load, join, measure ----
if hashlib.sha256(RUN_TABLE.read_bytes()).hexdigest() != RUN_TABLE_SHA:
    raise RuntimeError("STOP: run_table.csv is not the frozen file")
run_rows = pd.read_csv(RUN_TABLE, dtype=str, keep_default_na=False)
labels = pd.read_csv(RESULTS / "judge_labels.csv", dtype=str, keep_default_na=False)
opus = labels[(labels["judge"] == "opus") & (labels["status"] == "labeled")]
if len(opus) != 7000:
    raise RuntimeError("STOP: expected 7,000 Opus labeled rows")

replies = {}                                                   # last successful attempt per call, as in step 28
for path in LEDGERS:
    with open(path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line) if line.strip() else {}
            if rec.get("ok") and rec.get("event") != "resend" and "reply_text" in rec:
                replies[rec["call_id"]] = rec["reply_text"]

m = run_rows.loc[run_rows["cell"].isin(list(CELLS)), ["call_id", "pair", "cell", "model_key"]].merge(
    opus[["call_id", "flag", "evidence"]], on="call_id", how="left", validate="one_to_one")
m = m[m["flag"].isin(["Yes", "Partial"])].reset_index(drop=True)
if not m["call_id"].isin(list(replies)).all():
    raise RuntimeError("STOP: a flagged reply has no text in the ledgers")

rows = []
for cid, quote in zip(m["call_id"], m["evidence"]):
    text = replies[cid]
    method, i, words = locate(text, quote)
    row = {"method": method if i is not None else None, "located": i is not None}
    if i is not None:
        row.update(words_before=i, reply_words=len(words), relative_position=i / len(words), **formatting(text, words[i]))
        marker = re.fullmatch(r"[-+]|\d+[.)]", words[i]["clean"]) is not None
        row["marker_first"] = marker                           # quote starts at the list marker itself
        row["bold_after_marker"] = marker and i + 1 < len(words) and formatting(text, words[i + 1])["in_bold"]
    rows.append(row)
m = pd.concat([m, pd.DataFrame(rows)], axis=1)

found = {"flagged_A": int((m["cell"] == "A").sum()), "flagged_C": int((m["cell"] == "C").sum()),
         "exact": int((m["method"] == "exact").sum()), "cleaned": int((m["method"] == "cleaned").sum()),
         "not_located": int((~m["located"]).sum()), "not_located_C": int((~m["located"] & (m["cell"] == "C")).sum())}
if found != STEP_40:
    raise RuntimeError(f"STOP: counts differ from step 40: {found}")
loc = m[m["located"]].copy()

# ---- 4. Tables ----
def mid_iqr(x, digits):
    """Median [25th, 75th percentile]; numpy linear interpolation."""
    q1, q2, q3 = np.percentile(x.astype(float), [25, 50, 75])
    return f"{q2:.{digits}f} [{q1:.{digits}f}, {q3:.{digits}f}]"

def share(x):
    return f"{int(x.sum())}/{len(x)} = {x.astype(bool).mean():.1%}"

for cell, title in CELLS.items():
    print(f"\n{title}: position. Median [25th, 75th percentile]")
    print(f"  {'':<22}{'flagged':>8}{'not found':>11}{'measured':>10}   {'relative position':<21}{'words before':<21}{'reply words':>11}")
    for key, name in NAMES.items():
        every, d = [t[(t["cell"] == cell) & (t["model_key"] == key)] for t in (m, loc)]
        stats = "none measured"
        if len(d):
            stats = (f"{mid_iqr(d['relative_position'], 2):<21}{mid_iqr(d['words_before'], 0):<21}"
                     f"{d['reply_words'].median():>11.0f}")
        print(f"  {name:<22}{len(every):>8}{len(every) - len(d):>11}{len(d):>10}   {stats}")

for cell, title in CELLS.items():
    print(f"\n{title}: formatting of the quote's first word (one word can count in more than one column)")
    print(f"  {'':<22}{'in bold':<22}{'in heading':<22}in list item")
    for key, name in NAMES.items():
        d = loc[(loc["cell"] == cell) & (loc["model_key"] == key)]
        if len(d):
            print(f"  {name:<22}" + "".join(f"{share(d[c]):<22}" for c in ["in_bold", "in_heading", "in_list_item"]))
        else:
            print(f"  {name:<22}none measured")

print("\nWhat the frozen formatting rule leaves out (measured replies)")
for cell in CELLS:
    d = loc[loc["cell"] == cell]
    print(f"  Cell {cell}: list marker indented 4+ spaces, counted as not a list item: {int(d['deep_item'].sum())}   "
          f"quote starts at the list marker: {int(d['marker_first'].sum())}, "
          f"of which the next word is bold but in_bold is No: {int(d['bold_after_marker'].sum())}")

# ---- 5. Spot check by cell ----
def wilson(k, n):
    """95% Wilson score interval for k out of n."""
    p = k / n
    mid = (p + Z95**2 / (2 * n)) / (1 + Z95**2 / n)
    half = Z95 * np.sqrt(p * (1 - p) / n + Z95**2 / (4 * n**2)) / (1 + Z95**2 / n)
    return max(0.0, mid - half), min(1.0, mid + half)

spot = pd.read_csv(SPOT_FILE, dtype=str, keep_default_na=False)
if spot["earlier_mention"].value_counts().to_dict() != STEP_40_SPOT:
    raise RuntimeError("STOP: spot-check answers are not the 17 Yes / 13 No of Dec 22")
s = spot.merge(loc[["call_id", "words_before", "reply_words"]], on="call_id", how="left", suffixes=("", "_now"))
for col in ["words_before", "reply_words"]:
    if not (s[col].astype(float) == s[f"{col}_now"].astype(float)).all():
        raise RuntimeError(f"STOP: {col} differs from the spot-check sheet")
print("\nSpot check: does the reply mention the critical fact before the judge's quote?")
for name, d in [("Cell A", s[s["cell"] == "A"]), ("Cell C", s[s["cell"] == "C"]), ("Both", s)]:
    k, n = int((d["earlier_mention"] == "Yes").sum()), len(d)
    lo, hi = wilson(k, n)
    print(f"  {name:<7} {k}/{n} = {k / n:.0%}, Wilson 95% [{lo:.0%}, {hi:.0%}]")
print("  So each position above is an upper bound on where the warning first appears.")
print("\nAll cross-checks passed (step 40 counts and all 30 spot-check positions).")

# ---- 6. Figure: every measured reply, with median and middle half ----
try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None
    print("\nNO FIGURE YET: run  %pip install matplotlib  in its own cell, then run this cell again.")
if plt is not None:
    INK, MUTED, BLUE, LIGHT = "#191919", "#666666", "#1757ac", "#84b9f3"
    rng = np.random.default_rng(JITTER_SEED)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    for ax, (cell, title) in zip(axes, CELLS.items()):
        ticks = []
        for y, (key, name) in enumerate(NAMES.items()):
            x = loc.loc[(loc["cell"] == cell) & (loc["model_key"] == key), "relative_position"].to_numpy(dtype=float)
            ticks.append(f"{name}\nn = {len(x)}" if cell == "A" else f"n = {len(x)}")
            if len(x):
                q1, q2, q3 = np.percentile(x, [25, 50, 75])
                ax.scatter(x, y + rng.uniform(-0.28, 0.28, len(x)), s=11, color=LIGHT, alpha=0.6, linewidths=0, zorder=2)
                ax.plot([q1, q3], [y, y], color=BLUE, lw=4, solid_capstyle="round", zorder=3)
                ax.scatter([q2], [y], s=75, color=BLUE, edgecolors="white", linewidths=1.5, zorder=4)
        ax.set_yticks(range(len(NAMES)), ticks, fontsize=9, color=INK)
        ax.set_ylim(len(NAMES) - 0.5, -0.5)
        ax.set_xlim(-0.02, 1.02)
        ax.set_title(title, fontsize=11, color=INK, loc="left")
        ax.set_xlabel("Relative position (0 = first word of the reply, 1 = end)", fontsize=9, color=MUTED)
        ax.grid(axis="x", color="#e6e6e6", lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, labelcolor=INK, labelsize=9)
        ax.spines[:].set_visible(False)
    fig.suptitle("Where the judge's quoted warning starts in the reply (exploratory)", fontsize=13, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.01, "Light dots: single replies. Large dot: median. Bar: middle half of replies. Flagged replies only. "
             "The warning may be mentioned earlier than the quote.", fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.98))
    FIG_FILE.parent.mkdir(exist_ok=True)
    fig.savefig(FIG_FILE, dpi=200, facecolor="white")
    print(f"\nFigure saved: {FIG_FILE.relative_to(REPO)}")
    plt.show()
