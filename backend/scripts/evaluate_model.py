import os
import json
import joblib
from backend.config import MODEL_PATH, METADATA_PATH, SUPPORTED_CLASSES
from backend.scripts.train_model import train_and_save_model

def evaluate_model():
    if not os.path.exists(MODEL_PATH) or not os.path.exists(METADATA_PATH):
        print("Model or metadata not found. Training new model...")
        train_and_save_model()
        
    with open(METADATA_PATH, "r") as f:
        metadata = json.load(f)
        
    print("--- Model Evaluation Report ---")
    print(f"Model Type: {metadata.get('model_type')}")
    print(f"Supported Classes: {metadata.get('supported_classes')}")
    print(f"Validation Accuracy: {metadata.get('accuracy') * 100:.2f}%")
    
    if metadata.get('accuracy', 0.0) >= 0.95:
        print("Status: PASSED (Accuracy >= 95%)")
    else:
        print("Status: WARNING (Accuracy < 95%)")

if __name__ == "__main__":
    evaluate_model()
