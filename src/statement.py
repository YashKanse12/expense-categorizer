import re
import pandas as pd
from parser import parse
from predict import predict_with_confidence, THRESHOLD


def _norm(name):
    return re.sub(r"\s+", " ", str(name)).strip().lower()


def find_columns(df):
    cols = {_norm(c): c for c in df.columns}

    def pick(keywords, exclude=()):
        for k in keywords:
            for norm, original in cols.items():
                if k in norm and not any(e in norm for e in exclude):
                    return original
        return None

    return {
        "text": pick(["narration", "description", "particulars", "remarks", "details"]),
        "debit": pick(["debit", "withdrawal"]),
        "credit": pick(["credit", "deposit"]),
        "date": pick(["date"], exclude=["value"]),
    }


def to_amount(value):
    if pd.isna(value):
        return None
    try:
        x = float(str(value).replace(",", "").strip())
    except ValueError:
        return None
    return x if x > 0 else None


def categorize(text, debit, credit):
    info = parse(text)
    merchant = info["merchant"]
    if credit is not None:
        return "Money Received", None, merchant
    if info["transfer"]:
        return "Money Transfer", None, merchant
    if not merchant:
        return "No merchant found", None, merchant
    category, conf = predict_with_confidence(merchant)
    conf = round(float(conf), 2)
    if conf < THRESHOLD or category == "Money Received":
        return "Not sure", conf, merchant
    return category, conf, merchant

def process_statement(df):
    cols = find_columns(df)
    if cols["text"] is None or (cols["debit"] is None and cols["credit"] is None):
        return None, cols

    rows = []
    for _, r in df.iterrows():
        text = str(r[cols["text"]]).strip()
        if not text or text.lower() == "nan":
            continue
        debit = to_amount(r[cols["debit"]]) if cols["debit"] else None
        credit = to_amount(r[cols["credit"]]) if cols["credit"] else None
        if debit is None and credit is None:
            continue
        category, conf, merchant = categorize(text, debit, credit)
        date = ""
        if cols["date"] and not pd.isna(r[cols["date"]]):
            date = str(r[cols["date"]])
        rows.append({
            "date": date,
            "merchant": merchant,
            "amount": credit if credit is not None else debit,
            "kind": "credit" if credit is not None else "debit",
            "category": category,
            "confidence": conf,
        })

    if not rows:
        return None, cols

    result = pd.DataFrame(rows)
    spent = result[result["kind"] == "debit"].groupby("category")["amount"].sum()
    summary = [{"category": c, "amount": float(a)}
               for c, a in spent.sort_values(ascending=False).items()]
    received = float(result[result["kind"] == "credit"]["amount"].sum())
    data = {
        "rows": rows,
        "summary": summary,
        "received": received,
        "total": len(rows),
        "not_sure": sum(1 for x in rows if x["category"] == "Not sure"),

    }
    return data, cols