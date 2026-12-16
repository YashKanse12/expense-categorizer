import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from textutils import clean_text
from parser import parse

MODEL_CATEGORIES = ["Food", "Transport", "Bills", "Shopping",
                    "Entertainment", "Health", "Education"]
REPEAT = 5


def build_public_model():
    df = pd.read_csv("data/transactions.csv")
    texts = list(df["description"])
    labels = list(df["category"])

    real = pd.read_csv("data/realistic_train.csv")
    for text, label in zip(real["description"], real["category"]):
        info = parse(text)
        merchant = info["merchant"]
        if (not merchant) or info["type"] == "credit" or info["transfer"] or label not in MODEL_CATEGORIES:
            continue
        texts += [merchant] * REPEAT
        labels += [label] * REPEAT

    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    X = vec.fit_transform(pd.Series(texts).apply(clean_text))
    model = LogisticRegression(C=10, max_iter=1000)
    model.fit(X, labels)
    return vec, model