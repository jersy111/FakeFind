import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import joblib

# Load the CSV
data = pd.read_csv("ml_training_data.csv")

# Features and labels
X = data['text']
y = data['risk_score']

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Build a pipeline with TF-IDF + Naive Bayes
model = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('clf', MultinomialNB())
])

# Train the model
model.fit(X_train, y_train)

# Save the trained model
joblib.dump(model, "models/text_classifier.pkl")

# Optional: Check accuracy
accuracy = model.score(X_test, y_test)
print(f"Model trained. Accuracy: {accuracy*100:.2f}%")
