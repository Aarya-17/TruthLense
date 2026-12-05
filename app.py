"""TruthLens - AI based Fake News Detection (Flask backend)."""
import os, re, json, sqlite3, datetime
import joblib, numpy as np
from flask import Flask, request, jsonify, render_template

BASE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE, "model", "detector.joblib")
METRICS_PATH = os.path.join(BASE, "model", "metrics.json")
DB_PATH = os.path.join(BASE, "history.db")

if not os.path.exists(MODEL_PATH):
    import train_model
    train_model.main()

bundle = joblib.load(MODEL_PATH)
VEC, MODEL = bundle["vectorizer"], bundle["model"]
FEATURES = np.array(VEC.get_feature_names_out())

app = Flask(__name__)

# ---------------------------------------------------------------- database
def db():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

with db() as c:
    c.execute("""CREATE TABLE IF NOT EXISTS history(
        id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, snippet TEXT, verdict TEXT,
        fake_prob REAL, credibility INTEGER)""")

# ---------------------------------------------------------------- heuristics
CLICKBAIT = ["you won't believe", "shocking", "they don't want you to know", "wake up", "share this", "share before",
             "doctors hate", "miracle", "secret", "exposed", "bombshell", "hoax", "cover-up", "cover up", "deep state",
             "mainstream media", "do your own research", "100% true", "forward to", "before it gets deleted",
             "what happened next", "will blow your mind", "urgent"]
ATTRIB = ["according to", "said on", "officials said", "reported", "statement", "spokesperson", "study", "published",
          "confirmed", "data show", "survey", "press conference", "court", "ministry"]

def signals(text):
    low = text.lower()
    words = re.findall(r"[A-Za-z']+", text)
    caps = [w for w in words if len(w) > 3 and w.isupper()]
    caps_ratio = len(caps) / max(len(words), 1)
    excl = text.count("!")
    hits = [p for p in CLICKBAIT if p in low]
    attrib = [p for p in ATTRIB if p in low]
    has_numbers = bool(re.search(r"\d", text))
    out = []
    out.append({"name": "Sensational language", "status": "bad" if hits else "good",
                "detail": ("Found: " + ", ".join(hits[:5])) if hits else "No clickbait phrases detected"})
    out.append({"name": "ALL-CAPS usage", "status": "bad" if caps_ratio > .08 else ("warn" if caps_ratio > .03 else "good"),
                "detail": f"{len(caps)} shouting words ({caps_ratio*100:.1f}% of text)"})
    out.append({"name": "Exclamation marks", "status": "bad" if excl >= 3 else ("warn" if excl >= 1 else "good"),
                "detail": f"{excl} found"})
    out.append({"name": "Source attribution", "status": "good" if len(attrib) >= 2 else ("warn" if attrib else "bad"),
                "detail": ("Cites: " + ", ".join(attrib[:4])) if attrib else "No sources or official attribution found"})
    out.append({"name": "Facts & figures", "status": "good" if has_numbers else "warn",
                "detail": "Contains specific numbers/dates" if has_numbers else "No concrete figures or dates"})
    out.append({"name": "Length", "status": "good" if len(words) >= 40 else "warn",
                "detail": f"{len(words)} words" + ("" if len(words) >= 40 else " (short text = less reliable result)")})
    return out

def explain(vec_row, top=8):
    """Words pushing towards FAKE / REAL: tf-idf value x model coefficient."""
    coef = MODEL.coef_[0]
    idx = vec_row.nonzero()[1]
    contrib = [(FEATURES[i], float(vec_row[0, i] * coef[i])) for i in idx]
    fake = sorted([c for c in contrib if c[1] > 0], key=lambda x: -x[1])[:top]
    real = sorted([c for c in contrib if c[1] < 0], key=lambda x: x[1])[:top]
    return ([{"word": w, "weight": round(v, 3)} for w, v in fake],
            [{"word": w, "weight": round(abs(v), 3)} for w, v in real])

def analyze(text):
    text = re.sub(r"\s+", " ", text).strip()
    v = VEC.transform([text])
    p_fake = float(MODEL.predict_proba(v)[0][1])
    sig = signals(text)
    # blend model output with writing-style signals for the credibility score
    penalty = sum(8 if s["status"] == "bad" else 3 if s["status"] == "warn" else 0 for s in sig)
    cred = int(round(max(0, min(100, (1 - p_fake) * 100 - penalty * 0.35))))
    if p_fake >= 0.65: verdict = "FAKE"
    elif p_fake <= 0.35: verdict = "REAL"
    else: verdict = "UNCERTAIN"
    fake_words, real_words = explain(v)
    words = len(text.split())
    return {"verdict": verdict, "fake_prob": round(p_fake * 100, 1), "real_prob": round((1 - p_fake) * 100, 1),
            "credibility": cred, "signals": sig, "fake_words": fake_words, "real_words": real_words,
            "word_count": words, "highlight": [w["word"] for w in fake_words] if p_fake > 0.35 else [] }

def fetch_url(url):
    import requests
    from bs4 import BeautifulSoup
    r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0 TruthLens"})
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    for t in soup(["script", "style", "nav", "footer", "header", "aside"]): t.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    paras = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    return (title + ". " + " ".join(paras)).strip()

# ---------------------------------------------------------------- routes
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    data = request.get_json(force=True, silent=True) or {}
    text, url = (data.get("text") or "").strip(), (data.get("url") or "").strip()
    if url and not text:
        try:
            text = fetch_url(url)
        except Exception as e:
            return jsonify({"error": f"Could not read that link ({type(e).__name__}). Paste the article text instead."}), 400
    if len(text.split()) < 5:
        return jsonify({"error": "Please provide at least a sentence or two (5+ words) to analyze."}), 400
    res = analyze(text[:20000])
    res["source_url"] = url or None
    snippet = text[:110] + ("..." if len(text) > 110 else "")
    with db() as c:
        c.execute("INSERT INTO history(created,snippet,verdict,fake_prob,credibility) VALUES(?,?,?,?,?)",
                  (datetime.datetime.now().strftime("%d %b %Y, %H:%M"), snippet, res["verdict"], res["fake_prob"], res["credibility"]))
    res["text_preview"] = text[:1500]
    return jsonify(res)

@app.route("/api/batch", methods=["POST"])
def api_batch():
    data = request.get_json(force=True, silent=True) or {}
    items = [t.strip() for t in (data.get("texts") or []) if len(t.split()) >= 5][:50]
    out = [{"snippet": t[:90] + ("..." if len(t) > 90 else ""), **{k: analyze(t)[k] for k in ("verdict", "fake_prob", "credibility")}} for t in items]
    return jsonify({"results": out})

@app.route("/api/metrics")
def api_metrics():
    with open(METRICS_PATH) as f: m = json.load(f)
    with db() as c:
        rows = c.execute("SELECT verdict, COUNT(*) n FROM history GROUP BY verdict").fetchall()
    m["usage"] = {r["verdict"]: r["n"] for r in rows}
    return jsonify(m)

@app.route("/api/history")
def api_history():
    with db() as c:
        rows = c.execute("SELECT * FROM history ORDER BY id DESC LIMIT 100").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/history", methods=["DELETE"])
def api_clear():
    with db() as c: c.execute("DELETE FROM history")
    return jsonify({"ok": True})

if __name__ == "__main__":
    print("\n  TruthLens running ->  http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
