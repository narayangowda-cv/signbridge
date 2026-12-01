# SignBridge AI (Production Build v2)

SignBridge AI is an advanced, privacy-first Indian Sign Language (ISL) communication platform supporting both one-hand and two-hand recognition, live camera pipelines with MediaPipe Hand Landmarker, pluggable pre-trained models, emergency phrase cards, offline messaging, and text-to-speech / speech-to-text.

## 🔒 Non-Negotiable Preservation & No-Retraining Policy
- **Existing Trained Assets Preserved:** All manually collected training data, landmarks, vocabulary definitions, and the pre-trained gesture_model.pkl (RandomForest classifier trained on 62 classes) are safely imported and reused.
- **No Retraining Performed:** The application performs inference exclusively using existing checkpoints. No training scripts are invoked during installation, build, startup, or runtime.
- **SHA-256 Verified Migration:** Every migrated artifact has been verified via SHA-256 checksum comparison against the source repository.

## 📂 Project Structure
\\	ext
signbridge/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── MODEL.md
│   ├── MODEL_MIGRATION.md
│   ├── SUPPORTED_SIGNS.md
│   ├── PRIVACY.md
│   └── TEST_REPORT.md
├── data/
│   ├── imported/
│   │   └── existing-manual-training/
│   │       └── migration-manifest.json
│   └── README.md
├── models/
│   ├── existing-manual-model/
│   │   ├── gesture_model.pkl
│   │   └── model_metadata.json
│   ├── verified-isl-model/
│   │   ├── isl_model_advanced.tflite
│   │   └── README.md
│   └── README.md
├── frontend/
└── backend/
\
## 🚀 Getting Started

### Backend
\\ash
cd backend
python -m venv venv
# Activate venv
pip install -r requirements.txt
python main.py
\
### Frontend
\\ash
cd frontend
npm install
npm run dev
\