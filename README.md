# ScamShield AI — Scam Message Detector & Explanation Engine

ScamShield AI is an end-to-end, explainable machine learning application designed to detect scam messages (SMS phishing, fake job offers, crypto investment schemes, and package delivery frauds) and provide real-time, word-level explanations of *why* a message is classified as suspicious.

The application combines a **Python FastAPI backend** serving a trained **Scikit-Learn classifier** with a **modern glassmorphic single-page web dashboard**.

---

## 🌟 Key Features

* **Real-Time Classification**: Scores messages from 0% to 100% scam risk.
* **Explainable AI (XAI)**: Dynamically extracts terms from the input text and highlights them on the dashboard. Hovering on any highlighted word reveals its individual mathematical contribution (risk score) to the prediction.
* **Visual Breakdown**: Renders a term-importance bar chart showing which keywords triggered the classification.
* **Categorized Safety Advice**: Utilizes heuristic rules to classify the scam type (e.g. *Fake Job*, *Phishing*) and displays specific, actionable safety recommendations.
* **Interactive Simulator**: Features one-click pre-loaded scam and safe messages for quick testing and demonstration.
* **Global Model Insights**: Fetches and renders the top 20 global high-risk keywords learned by the model during training.

---

## 🛠️ Technology Stack

* **Backend**: FastAPI, Uvicorn, Python
* **Machine Learning**: Scikit-Learn (TF-IDF Vectorizer + Logistic Regression), Pandas
* **Frontend**: HTML5, Vanilla CSS3 (Custom Glassmorphism + Keyframe animations), Vanilla JavaScript (ES6)

---

## 📈 Model Performance & Nuances

The model is trained on the public **UCI SMS Spam Collection dataset**, augmented and oversampled (15x) with modern scam templates to handle specific modern fraud categories.

* **Validation Accuracy**: **98.06%**
* **Safe Messages (Ham)**: 99% Precision / 99% Recall
* **Scam Messages (Spam)**: 93% Precision / 96% Recall

### 💡 A Note on Accuracy
The high validation accuracy (98%) is typical for text classification with clean, distinct vocabularies (e.g. normal conversations vs. urgent scam phrases). However, because we oversampled custom scams to ensure high recall for modern job/crypto frauds, the validation score is slightly optimistic due to sentence-level repetitions. In real-world environments, accuracy will typically adjust to **85% - 90%** when encountering completely unseen scam templates (concept drift).

---

## 🚀 How to Run the App Locally

### 1. Set Up Your Environment
Clone this repository, navigate to the folder, and create a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate      # On Windows
source venv/bin/activate  # On macOS/Linux
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Download Data & Train the Model
Run the training script to fetch the dataset from the UCI Machine Learning Repository, apply custom oversampling, and train the classifier pipeline:
```bash
python train.py
```
This saves the trained model to `model/detector_model.pkl`.

### 4. Launch the Web Application
Start the FastAPI server:
```bash
python main.py
```

Open your browser and navigate to:
**http://127.0.0.1:8001**

---

## 📂 Project Structure

```
├── data/                    # UCI dataset download folder (git-ignored)
├── model/                   # Serialized model checkpoint (.pkl)
├── static/                  # Frontend assets
│   ├── index.html           # Main dashboard layout
│   ├── style.css            # Glassmorphic UI styling
│   └── app.js               # API integration & highlighting script
├── train.py                 # Pipeline training script
├── main.py                  # FastAPI server & Explanation Engine
└── requirements.txt         # Project dependencies
```
