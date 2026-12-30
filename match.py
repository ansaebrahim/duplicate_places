import re
import pandas as pd
from difflib import SequenceMatcher
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import precision_score, recall_score

SHORT = {"st": "street", "rd": "road", "ln": "lane", "ave": "avenue"}

def clean(text):
    words = re.findall(r"\w+", text.lower())
    return " ".join(SHORT.get(w, w) for w in words)

def similarity(a, b):
    return SequenceMatcher(None, clean(a), clean(b)).ratio()

df = pd.read_csv("pairs.csv")

df["name_score"] = df.apply(lambda r: similarity(r["name_a"], r["name_b"]), axis=1)
df["address_score"] = df.apply(lambda r: similarity(r["address_a"], r["address_b"]), axis=1)
df["same_category"] = (df["category_a"] == df["category_b"]).astype(int)
df["same_number"] = (df["address_a"].str.split().str[0] == df["address_b"].str.split().str[0]).astype(int)

X = df[["name_score", "address_score", "same_category", "same_number"]]
y = df["same"]

proba = cross_val_predict(LogisticRegression(), X, y, cv=3, method="predict_proba")[:, 1]
df["probability"] = proba.round(2)
df["predicted"] = (proba > 0.5).astype(int)

print(df[["name_a", "name_b", "same", "predicted", "probability"]].to_string())
print("Precision:", precision_score(y, df["predicted"]))
print("Recall:", recall_score(y, df["predicted"]))