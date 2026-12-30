import re
from difflib import SequenceMatcher
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from sklearn.linear_model import LogisticRegression

SHORT = {"st": "street", "rd": "road", "ln": "lane", "ave": "avenue"}

def clean(text):
    return " ".join(SHORT.get(w, w) for w in re.findall(r"\w+", text.lower()))

def similarity(a, b):
    return SequenceMatcher(None, clean(a), clean(b)).ratio()

def number(address):
    words = address.split()
    return words[0] if words else ""

def features(r):
    return [
        similarity(r["name_a"], r["name_b"]),
        similarity(r["address_a"], r["address_b"]),
        int(r["category_a"] == r["category_b"]),
        int(number(r["address_a"]) == number(r["address_b"])),
    ]

df = pd.read_csv("pairs.csv")
model = LogisticRegression().fit([features(r) for _, r in df.iterrows()], df["same"])

class Pair(BaseModel):
    name_a: str
    address_a: str
    category_a: str
    name_b: str
    address_b: str
    category_b: str

app = FastAPI()

@app.post("/match")
def match(pair: Pair):
    p = float(model.predict_proba([features(pair.model_dump())])[0, 1])
    return {"same": p > 0.5, "probability": round(p, 2)}