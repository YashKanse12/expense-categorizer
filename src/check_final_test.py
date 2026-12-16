import re
import pandas as pd
from textutils import clean_text

CATEGORIES = ["Food", "Transport", "Bills", "Shopping",
              "Entertainment", "Health", "Education"]

df = pd.read_csv("data/final_test.csv")
train = pd.read_csv("data/transactions.csv")
train_text = " ".join(train["description"].astype(str).str.lower())

print("rows:", len(df))
counts = df["category"].value_counts()
print(counts)
print("categories with fewer than 4 rows:", [c for c in CATEGORIES if counts.get(c, 0) < 4])

bad = df[~df["category"].isin(CATEGORIES)]
print("rows outside the 7 model categories:", list(bad.index + 2))

df["key"] = df["description"].astype(str).apply(lambda s: clean_text(s).strip().lower())
dups = df[df["key"].duplicated(keep=False)]
print("duplicate merchants (file line numbers):", list(dups.index + 2))

risky = df[df["description"].astype(str).str.contains(r"\d{6,}|@")]
print("lines with long numbers or '@', remove them:", list(risky.index + 2))


def seen(key):
    return bool(key) and re.search(r"\b" + re.escape(key) + r"\b", train_text) is not None


df["seen"] = df["key"].apply(seen)
print("merchants already in the training data:", int(df["seen"].sum()))
print("truly unseen merchants:", int((~df["seen"]).sum()))