# Model Specification & Migration Guide

## Imported Model Assets
- **Existing Manual Model:** RandomForest classifier (gesture_model.pkl) stored in models/existing-manual-model/. Trained on 62 classes including alphanumeric signs (1-9, A-Z) and common ISL phrases (hello, help, emergency, 	hank_you, etc.).
- **Pre-trained ISL Model:** Kairo ISL advanced model (isl_model_advanced.tflite) stored in models/verified-isl-model/ with evaluation reports.

## No-Retraining Guard
All model checkpoints and datasets are imported and reused as-is. No training scripts are executed during application build or runtime.
