# 🛡️ ScamShield AI — Scam Message Detector & Explanation Engine

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/scikit_learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="scikit-learn" />
  <img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" alt="JavaScript" />
  <img src="https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white" alt="CSS3" />
</p>

ScamShield AI is an end-to-end, explainable machine learning application designed to detect scam messages (SMS phishing, fake job offers, crypto investment schemes, and package delivery frauds) and provide real-time, word-level explanations of *why* a message is classified as suspicious.

The application combines a **Python FastAPI backend** serving a trained **Scikit-Learn classifier** with a **modern glassmorphic single-page web dashboard** serving as the interactive client.

---

## 🖼️ Preview

![ScamShield AI Dashboard](assets/scamshield.png)

---

## ✨ Features

* 📊 **Real-Time Classification**: Instantly scores messages from 0% to 100% scam risk.
* 🔍 **Explainable AI (XAI)**: Dynamically extracts terms from the input text and highlights them on the dashboard. Hovering on any highlighted word reveals its individual mathematical contribution (risk score) to the prediction.
* 📈 **Visual Breakdown**: Renders a term-importance bar chart showing which keywords triggered the classification.
* 🛡️ **Categorized Safety Advice**: Utilizes heuristic rules to classify the scam type (e.g. *Fake Job*, *Phishing*) and displays specific, actionable safety recommendations.
* 🎮 **Interactive Simulator**: Features one-click pre-loaded scam and safe messages for quick testing and demonstration.
* 🌐 **Global Model Insights**: Fetches and renders the top 20 global high-risk keywords learned by the model during training.

---

## 🛠️ Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Backend API** | FastAPI, Uvicorn | High-performance route serving, static file mounting |
| **Machine Learning** | Scikit-Learn | TF-IDF Vectorizer + Logistic Regression pipeline |
| **Data Processing** | Pandas, Numpy | Training data formatting and augmentation |
| **Frontend UI** | HTML5, CSS3, ES6 JS | Single-page UI with custom glassmorphic aesthetics |

---

## 📊 Model Performance & Metrics

The model is trained on the public **UCI SMS Spam Collection dataset**, augmented and oversampled (15x) with modern scam templates to handle specific modern fraud categories.

### Classification Report

| Class | Precision | Recall | F1-Score |
| :--- | :---: | :---: | :---: |
| **Safe Messages (Ham)** | `99%` | `99%` | `99%` |
| **Scam Messages (Spam)** | `93%` | `96%` | `95%` |
| **Overall Accuracy** | | | **`98.06%`** |

> [!NOTE]
> **A Note on Real-World Accuracy:**
> The high validation accuracy (98%) is typical for text classification with clean, distinct vocabularies (e.g. normal conversations vs. urgent scam phrases). However, because we oversampled custom scams to ensure high recall for modern job/crypto frauds, the validation score is slightly optimistic due to sentence-level repetitions. In real-world environments, accuracy will typically adjust to **85% - 90%** when encountering completely unseen scam templates (concept drift).

---

## ⚙️ How to Run the App Locally

### 1. Set Up Your Environment
Clone this repository, navigate to the folder, and create a virtual environment:
```powershell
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
👉 **http://127.0.0.1:8001**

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
