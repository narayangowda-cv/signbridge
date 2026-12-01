import os
import json
import joblib
import numpy as np
from typing import Dict, Any, List, Union

from backend.config import (
    MODEL_PATH,
    METADATA_PATH,
    TFLITE_ISL_MODEL_PATH,
    CONFIDENCE_THRESHOLD,
    SUPPORTED_CLASSES,
    SEEDED_ISL_ALPHANUMERIC,
)
from backend.core.feature_extraction import FeatureExtractor

try:
    from ai_edge_litert.interpreter import Interpreter as TFLITE_INTERPRETER
except ImportError:
    try:
        import tensorflow as tf
        TFLITE_INTERPRETER = tf.lite.Interpreter
    except ImportError:
        TFLITE_INTERPRETER = None


class GestureClassifier:
    def __init__(self):
        self.model_path = MODEL_PATH
        self.metadata_path = METADATA_PATH
        self.tflite_path = TFLITE_ISL_MODEL_PATH
        self.model = None
        self.metadata = {}
        self.tflite_interpreter = None
        self.tflite_input_details = None
        self.tflite_output_details = None
        self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path) and os.path.exists(self.metadata_path):
            try:
                self.model = joblib.load(self.model_path)
                with open(self.metadata_path, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)
            except Exception:
                self.model = None

        if TFLITE_INTERPRETER is not None and os.path.exists(self.tflite_path):
            try:
                self.tflite_interpreter = TFLITE_INTERPRETER(model_path=self.tflite_path)
                self.tflite_interpreter.allocate_tensors()
                self.tflite_input_details = self.tflite_interpreter.get_input_details()
                self.tflite_output_details = self.tflite_interpreter.get_output_details()
            except Exception:
                self.tflite_interpreter = None

    @staticmethod
    def _parse_hands(landmarks: List[Any]) -> List[np.ndarray]:
        if not landmarks:
            return []
        if isinstance(landmarks, list) and len(landmarks) == 21:
            hands = []
            for hand in landmarks[:2]:
                pts = np.array(
                    [
                        [float(lm.get("x", 0.0)), float(lm.get("y", 0.0)), float(lm.get("z", 0.0))]
                        if isinstance(lm, dict)
                        else [float(v) for v in lm[:3]]
                        for lm in hand
                    ],
                    dtype=np.float32,
                )
                hands.append(pts)
            return hands
        if len(landmarks) == 21:
            pts = np.array(
                [
                    [float(lm.get("x", 0.0)), float(lm.get("y", 0.0)), float(lm.get("z", 0.0))]
                    if isinstance(lm, dict)
                    else [float(v) for v in lm[:3]]
                    for lm in landmarks
                ],
                dtype=np.float32,
            )
            return [pts]
        return []

    @staticmethod
    def _encode_single_hand_65(pts: np.ndarray, is_left: float = 0.0) -> np.ndarray:
        coords = pts.copy().reshape(-1)
        wrist = coords[:3].copy()
        for i in range(21):
            coords[i * 3 : i * 3 + 3] -= wrist
        middle_mcp = coords[9 * 3 : 9 * 3 + 3]
        hand_size = float(np.linalg.norm(middle_mcp))
        if hand_size > 0.001:
            coords /= hand_size

        v1 = pts - pts
        v2 = pts - pts
        normal = np.cross(v1, v2)
        z_comp = -normal if is_left > 0.5 else normal
        is_palm = 1.0 if z_comp > 0 else 0.0
        return np.concatenate([coords, [is_palm, is_left]]).astype(np.float32)

    def _compute_two_hand_features_130(self, hands: List[np.ndarray]) -> np.ndarray:
        h1 = self._encode_single_hand_65(hands, is_left=0.0)
        h2 = self._encode_single_hand_65(hands, is_left=1.0) if len(hands) > 1 else np.zeros(65, dtype=np.float32)
        return np.concatenate([h1, h2]).reshape(1, 130)

    def _predict_tflite_isl(self, hands: List[np.ndarray]) -> tuple[str | None, float]:
        if self.tflite_interpreter is None or not hands:
            return None, 0.0

        features = self._compute_two_hand_features_130(hands)
        expected_shape = self.tflite_input_details["shape"]
        if expected_shape[-1] == 65:
            features = features[:, :65]
        elif expected_shape[-1] == 63:
            features = features[:, :63]

        self.tflite_interpreter.set_tensor(self.tflite_input_details["index"], features)
        self.tflite_interpreter.invoke()
        probs = self.tflite_interpreter.get_tensor(self.tflite_output_details["index"])

        best_idx = int(np.argmax(probs))
        conf = float(probs[best_idx])
        if 0 <= best_idx < len(SEEDED_ISL_ALPHANUMERIC):
            return SEEDED_ISL_ALPHANUMERIC[best_idx], conf
        return None, 0.0

    def _classify_seeded_word_pose(self, hands: List[np.ndarray]) -> tuple[str | None, float]:
        if not hands:
            return None, 0.0

        if len(hands) == 2:
            h1, h2 = hands, hands
            wrist_dist = float(np.linalg.norm(h1[:2] - h2[:2]))
            tip_dist = float(np.linalg.norm(h1[:2] - h2[:2]))
            if wrist_dist < 0.25 and tip_dist < 0.20:
                return "thank you", 0.95
            if wrist_dist < 0.35 and h1 < h1 and h2 < h2:
                return "home", 0.92

        pts = hands
        def dist(a, b):
            return float(np.linalg.norm(pts[a][:2] - pts[b][:2]))

        index_ext = dist(8, 0) > dist(6, 0) * 1.15
        middle_ext = dist(12, 0) > dist(10, 0) * 1.15
        ring_ext = dist(16, 0) > dist(14, 0) * 1.15
        pinky_ext = dist(20, 0) > dist(18, 0) * 1.15
        thumb_ext = dist(4, 5) > dist(3, 5) * 1.18

        ext_count = sum([index_ext, middle_ext, ring_ext, pinky_ext])
        hand_scale = max(dist(9, 0), 1e-4)
        pinch_dist = (dist(4, 8) + dist(4, 12)) / (2.0 * hand_scale)

        if thumb_ext and index_ext and pinky_ext and not middle_ext and not ring_ext:
            return "i love you", 0.96
        if pinch_dist < 0.30 and not pinky_ext:
            return "food", 0.94
        if ext_count == 4 and thumb_ext and dist(8, 12) / hand_scale > 0.35:
            return "hello", 0.95
        if index_ext and middle_ext and ring_ext and not pinky_ext:
            return "water", 0.93
        if thumb_ext and ext_count == 0 and pts < pts:
            return "help", 0.93
        if thumb_ext and ext_count == 0 and pts > pts:
            return "pain", 0.91
        if pinky_ext and not index_ext and not middle_ext and not ring_ext and not thumb_ext:
            return "emergency", 0.92
        return None, 0.0

    def predict(
        self,
        landmarks: List[Union[float, dict, list]],
        confidence_threshold: float = CONFIDENCE_THRESHOLD,
    ) -> Dict[str, Any]:
        if self.model is None and self.tflite_interpreter is None:
            self._load_model()

        try:
            hands = self._parse_hands(landmarks)
            if hands:
                custom_classes = self.metadata.get("custom_classes", [])
                if self.model is not None and custom_classes:
                    norm_list = FeatureExtractor.normalize_landmarks(hands.tolist())
                    features = np.array(norm_list, dtype=np.float32).reshape(1, -1)
                    probs = self.model.predict_proba(features)
                    best_idx = int(np.argmax(probs))
                    conf = float(probs[best_idx])
                    classes = getattr(self.model, "classes_", SUPPORTED_CLASSES)
                    pred = str(classes[best_idx])
                    if pred in custom_classes and conf >= 0.65:
                        return {
                            "status": "recognized",
                            "prediction": pred,
                            "confidence": round(conf, 4),
                            "hands_detected": len(hands),
                            "message": f"Custom sign ({len(hands)}H): {pred}",
                        }

                tflite_pred, tflite_conf = self._predict_tflite_isl(hands)
                word_pred, word_conf = self._classify_seeded_word_pose(hands)

                if word_pred is not None and word_conf >= tflite_conf:
                    return {
                        "status": "recognized",
                        "prediction": word_pred,
                        "confidence": round(word_conf, 4),
                        "hands_detected": len(hands),
                        "message": f"ISL Word ({len(hands)}H): {word_pred}",
                    }
                if tflite_pred is not None:
                    return {
                        "status": "recognized",
                        "prediction": tflite_pred,
                        "confidence": round(tflite_conf, 4),
                        "hands_detected": len(hands),
                        "message": f"ISL Sign ({len(hands)}H): {tflite_pred}",
                    }

            return {
                "status": "low_confidence",
                "prediction": None,
                "confidence": 0.0,
                "hands_detected": len(hands),
                "message": "Show one or both hands clearly in front of the camera.",
            }
        except Exception as e:
            return {"status": "low_confidence", "prediction": None, "confidence": 0.0, "message": f"Handled frame: {e}"}


gesture_classifier = GestureClassifier()
