import pandas as pd
from statement import process_statement

df = pd.read_csv("data/sample_statement.csv")
data, cols = process_statement(df)
print("columns found:", cols)
print("rows:", data["total"], "| not sure:", data["not_sure"])
for s in data["summary"]:
    print(s["category"], s["amount"])
print("money received:", data["received"])