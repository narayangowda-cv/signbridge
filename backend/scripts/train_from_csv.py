import os
import sys
import csv
import json
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from backend.config import BASE_DIR, MODEL_PATH, METADATA_PATH
from backend.core.feature_extraction import FeatureExtractor

CUSTOM_DATA_PATH = BASE_DIR / "backend" / "data" / "custom_landmarks.json"

def train_from_external_csv(csv_path: str):
    if not os.path.exists(csv_path):
        print(f"File not found: {csv_path}")
        sys.exit(1)

    print(f"Loading external sign landmark dataset from: {csv_path}")
    X, y = [], []

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader, None)
        if not headers:
            raise ValueError("CSV file is empty.")

        label_idx = next((i for i, h in enumerate(headers) if h.strip().lower() in ["label", "class", "sign", "target"]), len(headers) - 1)
        feature_indices = [i for i in range(len(headers)) if i != label_idx][:63]

        if len(feature_indices) < 63:
            raise ValueError(f"Expected 63 landmark columns (21 x 3), found {len(feature_indices)}.")

        for row in reader:
            if len(row) <= max(feature_indices + [label_idx]):
                continue
            try:
                raw_vals = [float(row[i]) for i in feature_indices]
                pts_21 = [[raw_vals[i], raw_vals[i + 1], raw_vals[i + 2]] for i in range(0, 63, 3)]
                norm_63 = FeatureExtractor.normalize_landmarks(pts_21)
                X.append(norm_63)
                y.append(row[label_idx].strip().lower().replace(" ", "_"))
            except Exception:
                continue

    if os.path.exists(CUSTOM_DATA_PATH):
        with open(CUSTOM_DATA_PATH, "r", encoding="utf-8") as f:
            custom_data = json.load(f)
        for custom_label, samples in custom_data.items():
            for s in samples:
                X.append(s)
                y.append(custom_label)

    if len(X) < 10:
        raise ValueError(f"Not enough valid landmark rows found ({len(X)}).")

    X_arr = np.array(X, dtype=np.float32)
    y_arr = np.array(y)
    all_classes = sorted(list(set(y_arr)))

    print(f"Training RandomForest on {len(X_arr)} normalized samples across {len(all_classes)} classes...")
    X_train, X_test, y_train, y_test = train_test_split(X_arr, y_arr, test_size=0.15, random_state=42, stratify=y_arr)

    clf = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42)
    clf.fit(X_train, y_train)

    acc = accuracy_score(y_test, clf.predict(X_test))
    print(f"Validation Accuracy across {len(all_classes)} signs: {acc * 100:.2f}%")

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(clf, MODEL_PATH)

    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "supported_classes": all_classes,
            "custom_classes": all_classes,
            "accuracy": float(acc),
            "n_features": 63,
            "model_type": "RandomForestClassifier"
        }, f, indent=2)

    print(f"Saved full multi-class model to {MODEL_PATH}")

if __name__ == "__main__":
    path = sys.argv if len(sys.argv) > 1 else str(BASE_DIR / "backend" / "data" / "isl_keypoints.csv")
    train_from_external_csv(path)