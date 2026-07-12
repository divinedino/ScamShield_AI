import os
import zipfile
import urllib.request
import pandas as pd
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

# Paths
DATA_DIR = "data"
ZIP_PATH = os.path.join(DATA_DIR, "smsspamcollection.zip")
FILE_PATH = os.path.join(DATA_DIR, "SMSSpamCollection")
MODEL_DIR = "model"
MODEL_PATH = os.path.join(MODEL_DIR, "detector_model.pkl")

# Direct URL to the UCI SMS Spam Collection zip
DATA_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00228/smsspamcollection.zip"

def setup_directories():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(MODEL_DIR, exist_ok=True)

def download_data():
    if not os.path.exists(FILE_PATH):
        print(f"Downloading dataset from {DATA_URL}...")
        urllib.request.urlretrieve(DATA_URL, ZIP_PATH)
        print("Extracting dataset...")
        with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall(DATA_DIR)
        print("Dataset extracted successfully.")
    else:
        print("Dataset already exists locally.")

def load_and_augment_data():
    # Load original dataset
    df = pd.read_csv(FILE_PATH, sep='\t', names=['label', 'text'])
    
    # Map label: spam -> 1, ham -> 0
    df['target'] = df['label'].map({'spam': 1, 'ham': 0})
    
    print(f"Original dataset: {len(df)} samples ({df['target'].sum()} spam, {len(df) - df['target'].sum()} ham)")
    
    # Let's augment the dataset with modern, specialized scam types to ensure high classification rate
    # on fake jobs, crypto investments, delivery issues, bank phishing, etc.
    augmented_scams = [
        # Job Scams
        "Hi, I'm a recruiter from HR. We have a part-time job offer. Work from home, earn $500 daily. Contact on Telegram: @hr_recruit_us",
        "Congratulations! Your application has been shortlisted for a remote Data Entry position. Start immediately, pay is $35/hour. Click here to join: job-offer-careers.net",
        "Work at your own convenience and earn up to $3000 weekly. Training provided. No experience required. Message us on WhatsApp: +1234567890",
        "Hi! We are looking for online assistants. Review hotels and get paid $100-$300 daily. Reply with 'YES' to start now.",
        "URGENT: Your resume has been selected for our international marketing project. Flexible hours. Message @recruiter_tele now to secure your spot.",
        
        # Crypto / Investment Scams
        "Double your crypto in 24 hours! Register on block-returns.com and get a 50% sign-up bonus today only. Fast payouts guaranteed.",
        "Earn passive income! Join our Telegram VIP signal group. Members make over $5,000 weekly with our automated AI trading bot. Click: bit.ly/crypto-wealth-now",
        "Exclusive opportunity: Invest $100 now and get $1,500 by tomorrow morning. 100% risk-free. Limited slots. Send money to this BTC address.",
        "Crypto mining contract starting at just $50. High daily returns. Instant withdrawals. Register at hash-mine-crypto.org",
        "Earn up to 10% daily ROI. Secure, verified smart contract. Do not miss out on this lifetime wealth opportunity: smart-yields.co",
        
        # Package Delivery Scams
        "USPS Notice: Your package could not be delivered due to an incorrect address. Please update your address and pay $1.50 shipping fee at: usps-redirection-track.info",
        "FedEx Alert: We tried to deliver your shipment today but no one was home. Please schedule a new delivery date at: fedex-package-reschedule.com",
        "Your DHL shipment is held at our local hub due to unpaid customs duties of $3.25. Pay online to release the package: dhl-customs-payment.com",
        "IPS Post: Your shipment is pending delivery. Resolve issues immediately or package will be returned to sender: postal-shipping-details.com",
        "Amazon Log: Your order delivery was unsuccessful. Update your delivery preferences to avoid return fees: amazon-delivery-verify.net",
        
        # Bank / Account Phishing Scams
        "WellsFargo: Urgent security notice. Unusual login attempt detected. To prevent account suspension, verify your details at: wellsfargo-security-validation.com",
        "Chase Alert: We detected suspicious activity on your credit card. Your card has been temporarily locked. Unlock here: chase-card-restore.com",
        "PayPal Security: Your account has been restricted due to violations. Log in to verify your identity and restore access: paypal-account-verify.org",
        "Bank of America: A transfer of $1,250.00 to John Doe is pending. If this was not you, cancel it immediately at: boa-transaction-cancel.com",
        "Netflix: Your subscription payment failed. Your account will be suspended in 24 hours. Update billing information here: netflix-billing-update.com"
    ]
    
    # Also add some clean modern messages to keep class balance and ensure we don't overfit
    augmented_hams = [
        "Hey, can you send me the slides for the meeting tomorrow? Thanks!",
        "Are we still meeting at the coffee shop at 3 PM? Let me know.",
        "Happy birthday! Hope you have a fantastic day ahead.",
        "Just finished the report. I'll email it to you in a few minutes.",
        "I'm running a bit late, should be there in about 10 minutes.",
        "Did you see the new movie that came out yesterday? It looks pretty good.",
        "Hey mom, I'll be home for dinner around 7. Can we have pasta?",
        "Don't forget to buy milk and bread on your way back home.",
        "Are you free this weekend? Let's go for a hike if the weather is nice.",
        "Hi, just checking in to see if you got the package I sent last week."
    ]
    
    # Create DataFrame for augmented data (oversampling the custom scams to teach the model modern patterns)
    aug_scam_df = pd.DataFrame({'text': augmented_scams * 15, 'label': 'spam', 'target': 1})
    aug_ham_df = pd.DataFrame({'text': augmented_hams * 5, 'label': 'ham', 'target': 0})
    
    # Combine
    df = pd.concat([df, aug_scam_df, aug_ham_df], ignore_index=True)
    print(f"Augmented dataset: {len(df)} samples ({df['target'].sum()} spam, {len(df) - df['target'].sum()} ham)")
    
    return df

def train_model():
    setup_directories()
    download_data()
    df = load_and_augment_data()
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        df['text'], df['target'], test_size=0.2, random_state=42, stratify=df['target']
    )
    
    # Pipeline: TF-IDF vectorizer + Logistic Regression
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words='english',
            min_df=2,
            sublinear_tf=True
        )),
        ('clf', LogisticRegression(C=5.0, max_iter=1000, class_weight='balanced', random_state=42))
    ])
    
    print("Training the classifier...")
    pipeline.fit(X_train, y_train)
    
    # Evaluate
    y_pred = pipeline.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {accuracy * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save the pipeline
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(pipeline, f)
    print(f"Model saved successfully to {MODEL_PATH}")
    
    # Extra check: print top features for Spam
    tfidf = pipeline.named_steps['tfidf']
    clf = pipeline.named_steps['clf']
    feature_names = tfidf.get_feature_names_out()
    coefficients = clf.coef_[0]
    
    # Combine feature names and coefficients
    feature_importance = sorted(
        zip(feature_names, coefficients),
        key=lambda x: x[1],
        reverse=True
    )
    
    print("\nTop 15 High-Risk Scam Features (Keywords):")
    for word, coef in feature_importance[:15]:
        print(f"  {word}: {coef:.4f}")

if __name__ == "__main__":
    train_model()
