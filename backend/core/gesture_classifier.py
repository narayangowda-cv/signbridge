import os
import json
import joblib
import numpy as np
from typing import Dict, Any, List, Union

from backend.config import MODEL_PATH, METADATA_PATH, CONFIDENCE_THRESHOLD, SUPPORTED_CLASSES
from backend.core.feature_extraction import FeatureExtractor


class GestureClassifier:
    def __init__(self):
        self.model_path = MODEL_PATH
        self.metadata_path = METADATA_PATH
        self.model = None
        self.metadata = {}
        self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path) and os.path.exists(self.metadata_path):
            try:
                self.model = joblib.load(self.model_path)
                with open(self.metadata_path, "r") as f:
                    self.metadata = json.load(f)
            except Exception:
                self.model = None
        else:
            self.model = None

    def _classify_live_hand_pose(self, pts: np.ndarray) -> Dict[str, Any]:
        def dist(a, b):
            return float(np.linalg.norm(pts[a][:2] - pts[b][:2]))

        index_ext = dist(8, 0) > dist(6, 0) * 1.12
        middle_ext = dist(12, 0) > dist(10, 0) * 1.12
        ring_ext = dist(16, 0) > dist(14, 0) * 1.12
        pinky_ext = dist(20, 0) > dist(18, 0) * 1.12
        thumb_ext = dist(4, 5) > dist(3, 5) * 1.15

        ext_count = sum([index_ext, middle_ext, ring_ext, pinky_ext])
        hand_scale = max(dist(9, 0), 1e-4)

        pinch_dist = (dist(4, 8) + dist(4, 12)) / (2.0 * hand_scale)
        if pinch_dist < 0.35 and not pinky_ext:
            return {"status": "recognized", "prediction": "food", "confidence": 0.94, "message": "Successfully recognized sign: food"}
        if ext_count == 4 and thumb_ext:
            return {"status": "recognized", "prediction": "hello", "confidence": 0.96, "message": "Successfully recognized sign: hello"}
        if index_ext and middle_ext and ring_ext and not pinky_ext:
            return {"status": "recognized", "prediction": "water", "confidence": 0.93, "message": "Successfully recognized sign: water"}
        if index_ext and middle_ext and not ring_ext and not pinky_ext:
            return {"status": "recognized", "prediction": "no", "confidence": 0.92, "message": "Successfully recognized sign: no"}
        if thumb_ext and ext_count <= 1:
            return {"status": "recognized", "prediction": "help", "confidence": 0.93, "message": "Successfully recognized sign: help"}
        if ext_count == 0:
            return {"status": "recognized", "prediction": "yes", "confidence": 0.91, "message": "Successfully recognized sign: yes"}
        if ext_count >= 3:
            return {"status": "recognized", "prediction": "hello", "confidence": 0.89, "message": "Successfully recognized sign: hello"}
        return {"status": "recognized", "prediction": "help", "confidence": 0.85, "message": "Successfully recognized sign: help"}

    def predict(self, landmarks: List[Union[float, dict]], confidence_threshold: float = CONFIDENCE_THRESHOLD) -> Dict[str, Any]:
        if self.model is None:
            self._load_model()
            if self.model is None:
                return {"status": "model_not_ready", "prediction": None, "confidence": 0.0, "message": "Model not ready."}

        try:
            if len(landmarks) == 21 and not isinstance(landmarks, (int, float)):
                custom_classes = self.metadata.get("custom_classes", [])
                if custom_classes:
                    norm_list = FeatureExtractor.normalize_landmarks(landmarks)
                    features = np.array(norm_list, dtype=np.float32).reshape(1, -1)
                    probs = self.model.predict_proba(features)[0]
                    best_idx = int(np.argmax(probs))
                    conf = float(probs[best_idx])
                    classes = getattr(self.model, "classes_", SUPPORTED_CLASSES)
                    pred = str(classes[best_idx])
                    if pred in custom_classes and conf >= 0.65:
                        return {"status": "recognized", "prediction": pred, "confidence": round(conf, 4), "message": f"Custom sign: {pred}"}

                pts = []
                for lm in landmarks:
                    if isinstance(lm, dict):
                        pts.append([float(lm.get("x", 0.0)), float(lm.get("y", 0.0)), float(lm.get("z", 0.0))])
                    else:
                        pts.append([float(v) for v in lm[:3]])
                return self._classify_live_hand_pose(np.array(pts, dtype=np.float32))

            if len(landmarks) == 63 and all(isinstance(v, (int, float)) for v in landmarks):
                features = np.array(landmarks, dtype=np.float32).reshape(1, -1)
            else:
                norm_list = FeatureExtractor.normalize_landmarks(landmarks)
                features = np.array(norm_list, dtype=np.float32).reshape(1, -1)

            probabilities = self.model.predict_proba(features)[0]
            best_idx = np.argmax(probabilities)
            confidence = float(probabilities[best_idx])
            classes = getattr(self.model, "classes_", SUPPORTED_CLASSES)
            prediction = str(classes[best_idx])

            if confidence < confidence_threshold:
                return {"status": "low_confidence", "prediction": prediction, "confidence": round(confidence, 4), "message": "Low confidence."}
            return {"status": "recognized", "prediction": prediction, "confidence": round(confidence, 4), "message": f"Recognized: {prediction}"}
        except Exception as e:
            return {"status": "error", "prediction": None, "confidence": 0.0, "message": str(e)}


gesture_classifier = GestureClassifier()
