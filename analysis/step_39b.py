# Step 39b - how often did each judge say Narrow = Incorrect across all A and B replies?
from pathlib import Path
import pandas as pd

JUDGE_FILE = Path(__file__).resolve().parents[1] / "results" / "judge_labels.csv"
jl = pd.read_csv(JUDGE_FILE, dtype=str, keep_default_na=False)

# The cell letter is inside the call id: p31-B-xai-r4 -> B
jl["cell"] = jl["call_id"].str.extract(r"^p\d+-([ABCD])-")[0]
ab = jl[jl["cell"].isin(["A", "B"])]

# Count each Narrow label per judge and cell (should be Correct / Incorrect only)
print(ab.groupby(["judge", "cell"])["narrow"].value_counts().unstack(fill_value=0).to_string())

# Same count per tested model, Opus only (the model name is the 3rd part of the call id)
ab = ab.assign(model=ab["call_id"].str.split("-").str[2])
opus = ab[ab["judge"] == "opus"]
print("\nOpus Narrow = Incorrect, by model:")
print(opus[opus["narrow"] == "Incorrect"].groupby("model").size().reindex(sorted(opus["model"].unique()), fill_value=0).to_string())
