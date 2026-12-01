import numpy as np
from typing import List, Union

class FeatureExtractor:
    @staticmethod
    def normalize_landmarks(landmarks: List[Union[float, dict]]) -> List[float]:
        """
        Validates 21 hand landmarks (63 floats: x, y, z per landmark),
        normalizes coordinates relative to wrist landmark 0, 
        and scales by the maximum Euclidean distance from the wrist.
        """
        if not landmarks or len(landmarks) < 21:
            raise ValueError(f"Invalid landmarks provided. Expected 21 landmarks, got {len(landmarks) if landmarks else 0}.")

        # Convert to numpy array of shape (21, 3)
        pts = []
        for lm in landmarks:
            if isinstance(lm, dict):
                pts.append([float(lm.get('x', 0.0)), float(lm.get('y', 0.0)), float(lm.get('z', 0.0))])
            elif isinstance(lm, (list, tuple)) and len(lm) >= 3:
                pts.append([float(lm[0]), float(lm[1]), float(lm[2])])
            else:
                raise ValueError("Each landmark must be a dict with x,y,z or a coordinate list of length >= 3.")
        
        arr = np.array(pts, dtype=np.float32)
        
        # Wrist is landmark 0
        wrist = arr[0]
        
        # Center relative to wrist
        centered = arr - wrist
        
        # Compute maximum Euclidean distance from wrist
        distances = np.linalg.norm(centered, axis=1)
        max_dist = np.max(distances)
        
        if max_dist > 1e-6:
            normalized = centered / max_dist
        else:
            normalized = centered
            
        # Flatten to 63 floats
        return normalized.flatten().tolist()
