import os
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

MODEL_PATH = "models/scam_model.pkl"

os.makedirs("models", exist_ok=True)

if os.path.exists(MODEL_PATH):
    with open(MODEL_PATH, "rb") as f:
        model, vectorizer = pickle.load(f)
else:
    model = LogisticRegression()
    vectorizer = TfidfVectorizer()
    X_dummy = ["this is a scam", "real company job offer"]
    y_dummy = [1, 0]
    X_vec = vectorizer.fit_transform(X_dummy)
    model.fit(X_vec, y_dummy)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump((model, vectorizer), f)

def classify_text(text: str):
    X_vec = vectorizer.transform([text])
    pred = model.predict(X_vec)[0]
    prob = model.predict_proba(X_vec)[0][1]
    return pred, prob

def auto_learn(text: str, label: int):
    global model, vectorizer
    X_vec = vectorizer.transform([text])
    model.partial_fit(X_vec, [label], classes=[0,1])
    with open(MODEL_PATH, "wb") as f:
        pickle.dump((model, vectorizer), f)
