# models/text_classifier.py
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import joblib
import os

ML_FILE = "ml_training_data.csv"
MODEL_FILE = "models/fake_job_model.pkl"
VEC_FILE = "models/vectorizer.pkl"

# Lazy-loaded cached model and vectorizer
_clf = None
_vec = None


def train_model():
    """Train model from ml_training_data.csv and save to disk."""
    global _clf, _vec

    if not os.path.exists(ML_FILE):
        raise FileNotFoundError(
            f"Training data not found at '{ML_FILE}'. "
            "Please run generate_advanced_training_data.py first."
        )

    df = pd.read_csv(ML_FILE)

    # Validate required columns
    if "text" not in df.columns or "label" not in df.columns:
        raise ValueError(
            "ml_training_data.csv must have 'text' and 'label' columns. "
            "Please run generate_advanced_training_data.py to regenerate it."
        )

    # Drop rows with missing text or labels
    df = df.dropna(subset=["text", "label"])

    if df.empty:
        raise ValueError("No valid training data found in ml_training_data.csv.")

    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(df["text"])
    y = df["label"]

    clf = MultinomialNB()
    clf.fit(X, y)

    os.makedirs("models", exist_ok=True)
    joblib.dump(clf, MODEL_FILE)
    joblib.dump(vectorizer, VEC_FILE)

    # Dynamically extract top 'fake' keywords from ML model features
    try:
        import numpy as np
        import json
        feature_names = vectorizer.get_feature_names_out()
        classes = list(clf.classes_)
        if "fake" in classes and "real" in classes:
            fake_idx = classes.index("fake")
            real_idx = classes.index("real")
            fake_log_probs = clf.feature_log_prob_[fake_idx]
            real_log_probs = clf.feature_log_prob_[real_idx]
            diff = fake_log_probs - real_log_probs
            
            # Select words that are very skewed towards 'fake' (e.g. diff > 1.0)
            valid_indices = np.where(diff > 1.0)[0]
            # Sort them by how stark the difference is, descending
            sorted_indices = valid_indices[np.argsort(diff[valid_indices])[::-1]]
            
            # Take the top 30 strongest signals
            top_indices = sorted_indices[:30]
            top_keywords = [str(feature_names[i]) for i in top_indices]
            
            # Extra safety check: if we somehow got completely unrelated words, filter out numeric words or short strings if needed
            # For now, rely on diff > 1.0.
            top_keywords = [k for k in top_keywords if len(k) > 2]
            
            with open("models/dynamic_keywords.json", "w") as f:
                json.dump(top_keywords, f)
            print(f"[ML] Saved {len(top_keywords)} dynamic keywords highly indicative of fake text.")
    except Exception as e:
        print(f"[ML] Could not extract dynamic keywords: {e}")

    _clf = clf
    _vec = vectorizer
    print(f"[ML] Model trained on {len(df)} samples and saved.")


def _load_model():
    """Load cached model, training if not present."""
    global _clf, _vec
    if _clf is None or _vec is None:
        if os.path.exists(MODEL_FILE) and os.path.exists(VEC_FILE):
            _clf = joblib.load(MODEL_FILE)
            _vec = joblib.load(VEC_FILE)
        else:
            train_model()
    return _clf, _vec


def predict_fake(text):
    """Predict whether job post text is 'fake' or 'real'."""
    clf, vec = _load_model()
    X = vec.transform([text])
    return str(clf.predict(X)[0])
