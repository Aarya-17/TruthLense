"""Trains several classifiers, picks the best, and saves model + metrics.
Datasets (first found wins):
  1. data/Fake.csv + data/True.csv   (Kaggle 'Fake and Real News' dataset)
  2. data/news.csv                   (columns: text,label  with label FAKE/REAL)
  3. data/sample_news.csv            (small built-in demo set)
"""
import os, re, json, joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

BASE = os.path.dirname(os.path.abspath(__file__))
DATA, MODEL = os.path.join(BASE, "data"), os.path.join(BASE, "model")
os.makedirs(MODEL, exist_ok=True)

def clean(t):
    t = str(t)
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()

def load():
    f, t = os.path.join(DATA, "Fake.csv"), os.path.join(DATA, "True.csv")
    if os.path.exists(f) and os.path.exists(t):
        fk, tr = pd.read_csv(f), pd.read_csv(t)
        mk = lambda d, l: pd.DataFrame({"text": (d.get("title", "").fillna("") + ". " + d["text"].fillna("")), "label": l})
        df = pd.concat([mk(fk, "FAKE"), mk(tr, "REAL")])
        # remove the 'Reuters' agency tag that leaks the label in the Kaggle data
        df["text"] = df["text"].str.replace(r"^.{0,60}\(Reuters\)\s*-\s*", "", regex=True)
        return df, "Kaggle Fake & Real News dataset"
    n = os.path.join(DATA, "news.csv")
    if os.path.exists(n):
        return pd.read_csv(n)[["text", "label"]], "Custom dataset (news.csv)"
    s = os.path.join(DATA, "sample_news.csv")
    if not os.path.exists(s):
        import make_sample_data  # noqa
    return pd.read_csv(s), "Built-in demo dataset"

def main():
    df, source = load()
    df = df.dropna().drop_duplicates(subset="text")
    df["label"] = df["label"].astype(str).str.upper().str.strip()
    df = df[df["label"].isin(["FAKE", "REAL"])]
    if len(df) > 30000:
        df = df.groupby("label", group_keys=False).apply(lambda g: g.sample(15000, random_state=1))
    df["text"] = df["text"].map(clean)
    y = (df["label"] == "FAKE").astype(int)
    Xtr, Xte, ytr, yte = train_test_split(df["text"], y, test_size=0.2, random_state=42, stratify=y)

    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_df=0.85, min_df=2, sublinear_tf=True, max_features=60000)
    Vtr, Vte = vec.fit_transform(Xtr), vec.transform(Xte)

    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=1000, C=3.0),
        "Passive Aggressive": SGDClassifier(loss="hinge", penalty=None, learning_rate="pa1", eta0=1.0, max_iter=60, random_state=1),
        "Naive Bayes": MultinomialNB(alpha=0.1),
        "Random Forest": RandomForestClassifier(n_estimators=120, n_jobs=-1, random_state=1),
    }
    results, best_name, best_acc, best_model = [], None, -1, None
    for name, m in candidates.items():
        m.fit(Vtr, ytr)
        p = m.predict(Vte)
        pr, rc, f1, _ = precision_recall_fscore_support(yte, p, average="binary", zero_division=0)
        acc = accuracy_score(yte, p)
        results.append({"name": name, "accuracy": round(acc * 100, 2), "precision": round(pr * 100, 2),
                        "recall": round(rc * 100, 2), "f1": round(f1 * 100, 2)})
        print(f"{name:22s} acc={acc:.4f} f1={f1:.4f}")
        if acc > best_acc: best_name, best_acc, best_model = name, acc, m

    # The web app needs probabilities + word weights -> always ship Logistic Regression for the UI
    # (it is calibrated and interpretable); the leaderboard still shows every model.
    lr = candidates["Logistic Regression"]
    cm = confusion_matrix(yte, lr.predict(Vte)).tolist()
    metrics = {"dataset": source, "samples": int(len(df)), "train_size": int(len(Xtr)), "test_size": int(len(Xte)),
               "deployed_model": "Logistic Regression", "best_model": best_name, "models": results,
               "confusion_matrix": cm, "fake_ratio": round(float(y.mean()) * 100, 1)}
    joblib.dump({"vectorizer": vec, "model": lr}, os.path.join(MODEL, "detector.joblib"))
    with open(os.path.join(MODEL, "metrics.json"), "w") as f: json.dump(metrics, f, indent=2)
    print("Saved model. Dataset:", source, "| samples:", len(df))

if __name__ == "__main__":
    main()
