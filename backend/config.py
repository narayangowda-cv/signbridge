import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    load_dotenv(Path(__file__).resolve().parent / ".env.example")

BASE_DIR = Path(__file__).resolve().parent.parent

JWT_SECRET = os.getenv("JWT_SECRET", "fallback-insecure-secret-please-change-in-production")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

DB_MODE = os.getenv("DB_MODE", "sqlite").lower()
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", str(BASE_DIR / "backend" / "data" / "signbridge.db"))

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_DYNAMODB_TABLE = os.getenv("AWS_DYNAMODB_TABLE", "")

CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.70"))

SEEDED_ISL_WORDS = [
    "hello", "water", "food", "help", "yes", "no",
    "thank you", "please", "sorry", "stop", "wait",
    "doctor", "hospital", "emergency", "pain", "medicine",
    "home", "family", "friend", "i love you"
]

SEEDED_ISL_ALPHANUMERIC = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J",
    "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T",
    "U", "V", "W", "X", "Y", "Z", "1", "2", "3", "4",
    "5", "6", "7", "8", "9"
]

SUPPORTED_CLASSES = SEEDED_ISL_WORDS + SEEDED_ISL_ALPHANUMERIC

MODEL_PATH = str(BASE_DIR / os.getenv("MODEL_PATH", "backend/models/gesture_model.pkl"))
METADATA_PATH = str(BASE_DIR / os.getenv("METADATA_PATH", "backend/models/model_metadata.json"))
TFLITE_ISL_MODEL_PATH = str(
    BASE_DIR / "backend" / "pretrained_weights" / "kairo_isl" / "isl_model_advanced.tflite"
)

cors_env = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:3001,http://localhost:3002,http://127.0.0.1:3000,http://127.0.0.1:3001,http://127.0.0.1:3002",
)
CORS_ORIGINS = [origin.strip() for origin in cors_env.split(",")]
