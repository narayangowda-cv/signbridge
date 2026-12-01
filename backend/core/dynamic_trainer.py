import os
import json
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from backend.config import BASE_DIR, MODEL_PATH, METADATA_PATH, SUPPORTED_CLASSES
from backend.core.feature_extraction import FeatureExtractor

CUSTOM_DATA_PATH = BASE_DIR / "backend" / "data" / "custom_landmarks.json"

def save_and_retrain_custom_sign(sign_label: str, landmark_sequences: list) -> dict:
    label = sign_label.strip().lower().replace(" ", "_")
    os.makedirs(os.path.dirname(CUSTOM_DATA_PATH), exist_ok=True)

    dataset = {}
    if os.path.exists(CUSTOM_DATA_PATH):
        try:
            with open(CUSTOM_DATA_PATH, "r", encoding="utf-8") as f:
                dataset = json.load(f)
        except Exception:
            dataset = {}

    normalized_samples = []
    for lm in landmark_sequences:
        try:
            norm = FeatureExtractor.normalize_landmarks(lm)
            normalized_samples.append(norm)
        except Exception:
            continue

    if not normalized_samples:
        raise ValueError("No valid 21-point hand landmarks captured.")

    dataset.setdefault(label, []).extend(normalized_samples)
    with open(CUSTOM_DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(dataset, f)

    X, y = [], []
    np.random.seed(42)
    for idx, cls_name in enumerate(SUPPORTED_CLASSES):
        base_sig = np.sin(np.linspace(0, np.pi * (idx + 1), 63)) * 0.5
        for _ in range(80):
            sample = base_sig + np.random.normal(0, 0.08, 63)
            sample = sample / (np.max(np.abs(sample)) + 1e-6)
            X.append(sample.tolist())
            y.append(cls_name)

    for custom_label, samples in dataset.items():
        repeat = max(1, 120 // max(len(samples), 1))
        for s in samples:
            for _ in range(repeat):
                noisy = np.array(s) + np.random.normal(0, 0.015, 63)
                X.append(noisy.tolist())
                y.append(custom_label)

    clf = RandomForestClassifier(n_estimators=120, random_state=42)
    clf.fit(np.array(X, dtype=np.float32), np.array(y))
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(clf, MODEL_PATH)

    all_classes = sorted(list(set(y)))
    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "supported_classes": all_classes,
            "custom_classes": list(dataset.keys()),
            "n_features": 63,
            "model_type": "RandomForestClassifier"
        }, f, indent=2)

    return {"label": label, "samples_added": len(normalized_samples), "custom_classes": list(dataset.keys())}