import os
import pandas as pd
from parser import parse
from public_model import build_public_model
from textutils import clean_text

THRESHOLD = 0.6
SETS = [
    ("13 real statement merchants", "data/real_test.csv"),
    ("20 unseen merchants", "data/unseen_test.csv"),
    ("27 synthetic raw lines", "data/realistic_test.csv"),
    ("final private test", "data/final_test.csv"),
]

print("Building the public model (same as the deployed one)...")
vec, model = build_public_model()


def predict(text, use_cutoff):
    info = parse(text)
    merchant = info["merchant"]
    if info["type"] == "credit":
        return "Money Received"
    if info["transfer"]:
        return "Money Transfer"
    if not merchant:
        return "No merchant found"
    probs = model.predict_proba(vec.transform([clean_text(merchant)]))[0]
    best = probs.argmax()
    category = model.classes_[best]
    if use_cutoff and (probs[best] < THRESHOLD or category == "Money Received"):
        return "Not sure"
    return category


def evaluate(name, path):
    if not os.path.exists(path):
        return
    df = pd.read_csv(path)
    n = len(df)
    raw_right = 0
    answered = 0
    answered_right = 0
    for text, expected in zip(df["description"], df["category"]):
        raw_right += predict(text, False) == expected
        got = predict(text, True)
        if got not in ("Not sure", "No merchant found"):
            answered += 1
            answered_right += got == expected
    print(name, "(", n, "rows )")
    print("  raw accuracy (forced to answer):", round(100 * raw_right / n), "%")
    print("  coverage (rows answered):       ", round(100 * answered / n), "%")
    if answered:
        print("  accuracy when it answers:       ", round(100 * answered_right / answered), "%")
    print("  strict (right / all rows):      ", round(100 * answered_right / n), "%")
    print()


for name, path in SETS:
    evaluate(name, path)