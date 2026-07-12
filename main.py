import os
import pickle
import re
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="Scam Message Detector API")

# Enable CORS for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
MODEL_PATH = os.path.join("model", "detector_model.pkl")

# Global variables to store model pipeline
model_pipeline = None
vectorizer = None
classifier = None

def load_model():
    global model_pipeline, vectorizer, classifier
    if os.path.exists(MODEL_PATH):
        try:
            with open(MODEL_PATH, 'rb') as f:
                model_pipeline = pickle.load(f)
            vectorizer = model_pipeline.named_steps['tfidf']
            classifier = model_pipeline.named_steps['clf']
            print("Model loaded successfully.")
        except Exception as e:
            print(f"Error loading model: {e}")
    else:
        print("Model file not found. Please run train.py first.")

@app.on_event("startup")
def startup_event():
    load_model()

class MessageRequest(BaseModel):
    message: str

def classify_scam_category(text: str) -> str:
    text_lower = text.lower()
    
    # Financial / Banking / Phishing
    if any(kw in text_lower for kw in ["bank", "chase", "wells", "fargo", "paypal", "verify", "suspended", "security", "login", "lock", "restrict", "billing", "netflix", "card", "account"]):
        return "SMS Phishing / Identity Fraud"
    
    # Fake Job Offers
    elif any(kw in text_lower for kw in ["job", "recruiter", "earn", "salary", "hourly", "work from home", "telegram", "resume", "data entry", "hiring", "apply", "whatsapp", "assistant"]):
        return "Fake Job Offer Scam"
    
    # Crypto / Investment Schemes
    elif any(kw in text_lower for kw in ["investment", "returns", "profit", "roi", "double", "crypto", "btc", "bitcoin", "vip", "trade", "signals", "invest"]):
        return "Crypto / Investment Scheme"
    
    # Package Delivery Scams
    elif any(kw in text_lower for kw in ["usps", "fedex", "dhl", "package", "delivery", "post", "shipment", "held", "customs", "address", "unsuccessful", "parcel"]):
        return "Package Delivery Scam"
    
    return "General Spam / Phishing"

def explain_prediction(text: str, is_scam: bool, scam_prob: float):
    if not is_scam:
        return {
            "category": "Safe Message",
            "explanation": f"This message appears to be safe. The system evaluated it as having a very low scam risk ({scam_prob * 100:.1f}%). No suspicious patterns or phrases were detected.",
            "risk_terms": []
        }
    
    # 1. Classify Category
    category = classify_scam_category(text)
    
    # 2. Extract word contributions (TF-IDF * Logistic Regression Coefficient)
    # Clean text to extract words
    words = re.findall(r'\b\w+\b', text.lower())
    
    # Get feature names and coefficients
    feature_names = vectorizer.get_feature_names_out()
    coefs = classifier.coef_[0]
    
    # Map word -> coefficient for easy lookup
    feature_coef_map = dict(zip(feature_names, coefs))
    
    # Extract terms (including 1-grams and 2-grams that appear in the text)
    risk_terms = []
    
    # 1-grams
    for word in set(words):
        if word in feature_coef_map:
            score = feature_coef_map[word]
            if score > 0:  # Positively correlates with spam
                risk_terms.append({
                    "word": word,
                    "score": float(score)
                })
                
    # 2-grams (phrases)
    for i in range(len(words) - 1):
        phrase = f"{words[i]} {words[i+1]}"
        if phrase in feature_coef_map:
            score = feature_coef_map[phrase]
            if score > 0:
                risk_terms.append({
                    "word": phrase,
                    "score": float(score)
                })
                
    # Sort by risk score descending and remove duplicates (prefer phrases over single words if they match)
    risk_terms = sorted(risk_terms, key=lambda x: x['score'], reverse=True)
    
    # Keep top 6 risk terms
    top_risk_terms = risk_terms[:6]
    
    # Synthesize plain explanation
    keywords_list = [t['word'] for t in top_risk_terms]
    keywords_str = ", ".join([f"'{kw}'" for kw in keywords_list])
    
    explanation_parts = [
        f"This message was flagged as a scam with a risk probability of {scam_prob * 100:.1f}%.",
        f"It matches patterns associated with a **{category}**."
    ]
    
    if keywords_list:
        explanation_parts.append(
            f"The primary triggers contributing to this warning are: {keywords_str}."
        )
    
    # Add category-specific safety advice
    if "Phishing" in category:
        explanation_parts.append(
            "**Safety Advice:** Banks and service providers will never ask you to verify credentials or unlock accounts via a random text link. Do not click the link."
        )
    elif "Job" in category:
        explanation_parts.append(
            "**Safety Advice:** Legitimate job offers will not hire you immediately via Telegram/WhatsApp or demand payment for materials. Avoid chatting with these contacts."
        )
    elif "Investment" in category:
        explanation_parts.append(
            "**Safety Advice:** Schemes offering guaranteed, massive overnight returns or requiring crypto transfers are always fraudulent. Never send funds."
        )
    elif "Package" in category:
        explanation_parts.append(
            "**Safety Advice:** Delivery services (USPS, FedEx, DHL) do not send texts with unofficial links requesting unpaid duties or updated addresses. Track directly on their official site."
        )
    else:
        explanation_parts.append(
            "**Safety Advice:** Treat all unsolicited messages containing links or asking for personal details with caution."
        )
        
    explanation = " ".join(explanation_parts)
    
    return {
        "category": category,
        "explanation": explanation,
        "risk_terms": top_risk_terms
    }

@app.post("/api/detect")
def detect_scam(request: MessageRequest):
    global model_pipeline
    if model_pipeline is None:
        # Try to reload
        load_model()
        if model_pipeline is None:
            raise HTTPException(status_code=503, detail="Model is not loaded. Please train the model first.")
            
    text = request.message.strip()
    if not text:
        return {
            "is_scam": False,
            "scam_probability": 0.0,
            "category": "Safe",
            "explanation": "Empty message received.",
            "risk_terms": []
        }
        
    # Get probability
    prob = model_pipeline.predict_proba([text])[0]
    scam_prob = prob[1]
    is_scam = bool(model_pipeline.predict([text])[0] == 1)
    
    # Threshold adjustment: classify as scam if probability is above 0.4 for higher sensitivity
    if scam_prob > 0.4:
        is_scam = True
        
    explanation_data = explain_prediction(text, is_scam, scam_prob)
    
    return {
        "is_scam": is_scam,
        "scam_probability": float(scam_prob),
        **explanation_data
    }

@app.get("/api/model-info")
def get_model_info():
    global model_pipeline, vectorizer, classifier
    if model_pipeline is None:
        load_model()
        if model_pipeline is None:
            return {"status": "Model not trained"}
            
    # Get top 20 global keywords for spam
    feature_names = vectorizer.get_feature_names_out()
    coefs = classifier.coef_[0]
    
    top_features = sorted(
        zip(feature_names, coefs),
        key=lambda x: x[1],
        reverse=True
    )[:20]
    
    return {
        "status": "Loaded",
        "algorithm": "TF-IDF + Logistic Regression",
        "top_scam_features": [{"word": word, "coefficient": float(coef)} for word, coef in top_features]
    }

# Mount static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)
