# 🔍 TruthLens – AI-Based Fake News Detection

**TruthLens** is an AI-powered Fake News Detection web application that uses Natural Language Processing (NLP) and Machine Learning to classify news content as **FAKE, REAL, or UNCERTAIN**.

The application also provides credibility scores and explainable predictions to help users understand the classification results.

## ✨ Features

- **News Classification:** Classifies news as FAKE, REAL, or UNCERTAIN.
- **Credibility Score:** Displays fake/real probabilities with a visual credibility gauge.
- **Article Extraction:** Accepts news text or article URLs.
- **Explainable AI:** Highlights words that influence the prediction.
- **Credibility Checklist:** Analyzes clickbait, capital letters, punctuation, sources, and article length.
- **Batch Prediction:** Supports multiple news entries with CSV download.
- **Model Insights:** Displays model comparison, confusion matrix, and dataset information.
- **Prediction History:** Stores previous predictions using SQLite.
- **Responsive Interface:** Supports dark and light themes.

## 🛠️ Technologies Used

- Python
- Flask
- Natural Language Processing (NLP)
- Machine Learning
- SQLite
- HTML, CSS and JavaScript

## 📂 Project Structure

```text
TruthLense/
│
├── app.py
├── train_model.py
├── make_sample_data.py
├── convert_tiff_to_png.py
├── requirements.txt
├── run.bat
├── run.sh
├── history.db
│
├── templates/
│
├── static/
│
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.9 or above
- pip

### Steps

1. Clone the repository:

```bash
git clone https://github.com/Aarya-17/TruthLense.git
```

2. Open the project directory:

```bash
cd TruthLense
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the virtual environment.

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
python app.py
```

7. Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 📊 Dataset

For training with the recommended real dataset, use the Fake and Real News Dataset available on Kaggle (`Fake.csv` and `True.csv`).

Place the dataset files inside the `data/` directory and run the training script as described in the project setup.

## 🎯 Project Objective

The main objective of TruthLens is to demonstrate how Machine Learning and NLP can help identify potentially misleading news content and provide understandable explanations for predictions.

## 👩‍💻 Author

**Aarya Salunkhe**

GitHub: [@Aarya-17](https://github.com/Aarya-17)

---

*TruthLens – Making information more transparent through AI.*
