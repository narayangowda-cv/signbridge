import os
import json
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from backend.config import MODEL_PATH, METADATA_PATH, SUPPORTED_CLASSES

def generate_synthetic_landmarks(num_samples_per_class: int = 150):
    X = []
    y = []
    
    np.random.seed(42)
    
    for idx, class_name in enumerate(SUPPORTED_CLASSES):
        # Create distinct signature bases for each class in normalized 63-dim space
        base_signature = np.sin(np.linspace(0, np.pi * (idx + 1), 63)) * 0.5
        
        for _ in range(num_samples_per_class):
            noise = np.random.normal(0, 0.08, 63)
            sample = base_signature + noise
            # Normalize to match feature extractor convention
            sample = sample / (np.max(np.abs(sample)) + 1e-6)
            X.append(sample.tolist())
            y.append(class_name)
            
    return np.array(X, dtype=np.float32), np.array(y)

def train_and_save_model():
    print("Generating synthetic 63-feature hand landmark samples for ISL classes...")
    X, y = generate_synthetic_landmarks(num_samples_per_class=200)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print(f"Training RandomForestClassifier on {len(X_train)} samples across {len(SUPPORTED_CLASSES)} classes...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Model validation accuracy: {acc * 100:.2f}%")
    
    if acc < 0.90:
        print("Warning: Accuracy is below 90%.")
        
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    
    joblib.dump(clf, MODEL_PATH)
    
    metadata = {
        "supported_classes": SUPPORTED_CLASSES,
        "accuracy": float(acc),
        "n_features": 63,
        "model_type": "RandomForestClassifier"
    }
    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=2)
        
    print(f"Successfully saved gesture model to {MODEL_PATH} and metadata to {METADATA_PATH}")

if __name__ == "__main__":
    train_and_save_model()
