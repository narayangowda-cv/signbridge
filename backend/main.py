import json
from typing import List, Optional, Any
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from mangum import Mangum
from pydantic import BaseModel, Field

from backend.config import CONFIDENCE_THRESHOLD, SUPPORTED_CLASSES, CORS_ORIGINS
from backend.core.database import db_repo
from backend.core.security import (
    verify_password,
    create_access_token,
    get_current_user,
    require_role,
)
from backend.core.gesture_classifier import gesture_classifier
from backend.core.phrase_matching import phrase_matcher

app = FastAPI(
    title="SignBridge AI API",
    description="Production-ready real-time ISL & ASL translation, voice/text synthesis, emergency SOS, and RBAC backend.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class UserRegister(BaseModel):
    email: str
    password: str
    role: Optional[str] = "user"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    email: str
    role: str


class GesturePredictRequest(BaseModel):
    landmarks: List[Any] = Field(..., description="1-hand (21 landmarks) or 2-hand (2 x 21 landmarks)")
    confidence_threshold: Optional[float] = CONFIDENCE_THRESHOLD


class PhraseMatchRequest(BaseModel):
    query: str


class PhraseItem(BaseModel):
    id: Optional[str] = None
    sign_key: Optional[str] = None
    display_text: Optional[str] = None
    english_text: Optional[str] = None
    video: Optional[str] = ""
    synonyms: List[str] = []
    supported: bool = True
    isl_validated: bool = True
    category: str = "general"


class HistoryLogCreate(BaseModel):
    direction: str = Field(..., description="e.g. 'sign_to_text' or 'speech_to_sign'")
    input_data: str
    output_text: str
    confidence: float = 1.0


class CustomSignRecordRequest(BaseModel):
    label: str
    landmarks_batch: list


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "db_mode": db_repo.db_mode,
        "model_ready": gesture_classifier.tflite_interpreter is not None or gesture_classifier.model is not None,
        "supported_classes": SUPPORTED_CLASSES,
    }


@app.post("/auth/register", response_model=TokenResponse)
def register_user(payload: UserRegister):
    existing = db_repo.get_user_by_email(payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered.")
    user_id = f"user_{abs(hash(payload.email))}"
    role = payload.role if payload.role in ["user", "educator", "admin"] else "user"
    user_data = db_repo.create_user(user_id, payload.email, payload.password, role)
    token = create_access_token({"sub": user_data["id"], "role": user_data["role"]})
    return {"access_token": token, "token_type": "bearer", "email": user_data["email"], "role": user_data["role"]}


@app.post("/auth/login", response_model=TokenResponse)
def login_user(form_data: OAuth2PasswordRequestForm = Depends()):
    user = db_repo.get_user_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password.")
    token = create_access_token({"sub": user["id"], "role": user["role"]})
    return {"access_token": token, "token_type": "bearer", "email": user["email"], "role": user["role"]}


@app.get("/vocabulary")
def get_vocabulary():
    return {
        "supported_classes": SUPPORTED_CLASSES,
        "phrases": phrase_matcher.phrases,
        "emergency_phrases": phrase_matcher.emergency_phrases,
    }


@app.post("/vocabulary/phrase")
def upsert_phrase(phrase: PhraseItem, current_user: dict = Depends(require_role(["admin", "educator"]))):
    phrase_id = phrase.id or phrase.sign_key or f"phrase_{abs(hash(phrase.display_text or phrase.english_text or ''))}"
    text_val = phrase.display_text or phrase.english_text or phrase_id
    phrase_dict = {
        "id": phrase_id,
        "display_text": text_val,
        "video": phrase.video or "",
        "synonyms": phrase.synonyms,
        "supported": phrase.supported,
        "isl_validated": phrase.isl_validated,
        "category": phrase.category,
    }
    existing_idx = next((i for i, p in enumerate(phrase_matcher.phrases) if p.get("id") == phrase_id), -1)
    if existing_idx >= 0:
        phrase_matcher.phrases[existing_idx] = phrase_dict
    else:
        phrase_matcher.phrases.append(phrase_dict)
    try:
        with open(phrase_matcher.phrases_path, "w", encoding="utf-8") as f:
            json.dump(phrase_matcher.phrases, f, indent=2)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save phrase: {e}")
    return {"status": "success", "message": f"Phrase '{text_val}' successfully saved.", "phrase": phrase_dict}


@app.post("/vocabulary/record-sign")
def record_custom_sign(payload: CustomSignRecordRequest):
    from backend.core.dynamic_trainer import save_and_retrain_custom_sign
    try:
        res = save_and_retrain_custom_sign(payload.label, payload.landmarks_batch)
        gesture_classifier._load_model()
        return {"status": "success", **res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/predict-gesture")
def predict_gesture(payload: GesturePredictRequest):
    threshold = payload.confidence_threshold if payload.confidence_threshold is not None else CONFIDENCE_THRESHOLD
    return gesture_classifier.predict(payload.landmarks, confidence_threshold=threshold)


@app.post("/match-phrase")
def match_phrase(payload: PhraseMatchRequest):
    return phrase_matcher.match_phrase(payload.query)


@app.get("/history")
def get_history(current_user: dict = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    return {"status": "success", "history": db_repo.get_conversation_logs(current_user["id"], limit=100)}


@app.post("/history")
def add_history(payload: HistoryLogCreate, current_user: dict = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    log_id = f"log_{abs(hash(payload.input_data + payload.output_text + str(datetime.utcnow())))}"
    item = db_repo.add_conversation_log(
        log_id, current_user["id"], payload.direction, payload.input_data, payload.output_text, payload.confidence
    )
    return {"status": "success", "log": item}


@app.delete("/history")
def clear_history(current_user: dict = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    db_repo.delete_conversation_logs(current_user["id"])
    return {"status": "success", "message": "Conversation history cleared."}


handler = Mangum(app)
