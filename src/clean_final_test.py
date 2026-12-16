import re
import shutil
import pandas as pd

MODEL_CATEGORIES = ["Food", "Transport", "Bills", "Shopping",
                    "Entertainment", "Health", "Education"]
LOOKUP = {c.lower(): c for c in MODEL_CATEGORIES}
LOOKUP.update({"travel": "Transport", "shoppping": "Shopping"})

shutil.copy("data/final_test.csv", "data/final_test_before_clean.csv")

df = pd.read_csv("data/final_test.csv", skipinitialspace=True, dtype=str).fillna("")


def clean_desc(s):
    s = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def fix_category(c):
    return LOOKUP.get(re.sub(r"[^a-z]", "", c.lower()))


df["description"] = df["description"].apply(clean_desc)
df["category"] = df["category"].apply(fix_category)

bad = df[df["category"].isna() | (df["description"] == "")]
print("dropped rows (file line numbers):", list(bad.index + 2))
df = df.dropna(subset=["category"])
df = df[df["description"] != ""]
df = df.drop_duplicates("description")
df.to_csv("data/final_test.csv", index=False)
print("saved", len(df), "rows")
print(df["category"].value_counts())