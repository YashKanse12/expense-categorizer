import pandas as pd
from parser import parse
from public_model import build_public_model
from textutils import clean_text

DEV_SETS = ["data/real_test.csv", "data/unseen_test.csv"]

vec, model = build_public_model()


def predict(text):
    info = parse(text)
    merchant = info["merchant"]
    if info["type"] == "credit":
        return "Money Received", 1.0, False
    if info["transfer"]:
        return "Money Transfer", 1.0, False
    if not merchant:
        return "No merchant found", 0.0, False
    probs = model.predict_proba(vec.transform([clean_text(merchant)]))[0]
    best = probs.argmax()
    return model.classes_[best], float(probs[best]), True


df = pd.concat([pd.read_csv(p) for p in DEV_SETS], ignore_index=True)
results = []
for text, expected in zip(df["description"], df["category"]):
    category, conf, from_model = predict(text)
    results.append((category, conf, from_model, category == expected))

n = len(results)
print("rows:", n)
print("cutoff | answered | coverage | right of answered | accuracy when answering")
for th in [0.4, 0.5, 0.55, 0.6, 0.65, 0.7]:
    answered = [r for r in results
                if r[1] >= th and r[0] != "No merchant found"
                and not (r[2] and r[0] == "Money Received")]
    right = sum(1 for r in answered if r[3])
    acc = round(100 * right / len(answered)) if answered else 0
    print(th, "|", len(answered), "|", round(100 * len(answered) / n), "% |", right, "|", acc, "%")