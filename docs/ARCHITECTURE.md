# SignBridge AI Architecture & Pipeline Specification

## Architecture Overview
SignBridge AI is built as a privacy-first, local-first Indian Sign Language (ISL) communication platform consisting of:
1. **Frontend (Next.js / React + TypeScript + Tailwind CSS):** Responsive views for Live Communication, Emergency phrases, Practice, Learn, History, and Settings. Local MediaPipe Hand Landmarker integration running entirely in the browser.
2. **Backend (FastAPI / Python):** Optional text assistance (Gemini API integration), vocabulary database, session storage, and administrative utilities. Camera data and landmarks never leave the local browser.

## Hand Detection & Recognition Pipeline
- Uses MediaPipe Tasks Vision Hand Landmarker configured with 
umHands: 2.
- Tracks up to two hands simultaneously, capturing per-hand landmarks (x, y, z) and handedness scores (Left / Right).
- Pluggable model registry supporting existing-manual-model (gesture_model.pkl) and erified-isl-model (isl_model_advanced.tflite).
