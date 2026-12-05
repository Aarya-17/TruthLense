# TruthLens – AI Based Fake News Detection

NLP + Machine Learning web app that classifies news as **FAKE / REAL / UNCERTAIN**, gives a
credibility score, and explains the decision.

## Features
- Paste text or an article link (auto-extracts the article)
- Fake/Real probability + animated credibility gauge
- Credibility checklist (clickbait, ALL-CAPS, exclamations, sources, facts, length)
- Explainable AI: words pushing toward FAKE or REAL, highlighted in the text
- Batch mode (up to 50 lines) with CSV download
- Model Insights: 4-model leaderboard, confusion matrix, dataset info
- History (SQLite), dark/light theme, fully responsive

## Run (Windows)
Install Python 3.9+ (tick "Add to PATH"), then double-click **run.bat**, or:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
## Run (Mac / Linux)
```
./run.sh
```
Open **http://127.0.0.1:5000**

## Use the real dataset (recommended)
1. Download "Fake and Real News Dataset" from Kaggle (Fake.csv, True.csv).
2. Put both files in the `data/` folder.
3. `python train_model.py` then `python app.py`.

## Structure
```
app.py            Flask server + API
train_model.py    trains/compares models, saves model/
make_sample_data.py  builds the demo dataset
templates/ static/   UI
```
