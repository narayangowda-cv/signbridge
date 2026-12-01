import sqlite3
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import boto3

from backend.config import DB_MODE, SQLITE_DB_PATH, AWS_REGION, AWS_DYNAMODB_TABLE
from backend.core.security import get_password_hash

class DatabaseRepository:
    def __init__(self):
        self.db_mode = DB_MODE
        self.sqlite_path = SQLITE_DB_PATH
        self.dynamodb_table_name = AWS_DYNAMODB_TABLE
        os.makedirs(os.path.dirname(self.sqlite_path), exist_ok=True)
        if self.db_mode == "sqlite":
            self._init_sqlite()
        elif self.db_mode == "dynamodb":
            self._init_dynamodb()
        self._seed_demo_data()

    def _get_sqlite_connection(self):
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_sqlite(self):
        conn = self._get_sqlite_connection()
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TEXT NOT NULL
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversation_logs (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            direction TEXT NOT NULL,
            input_data TEXT NOT NULL,
            output_text TEXT NOT NULL,
            confidence REAL NOT NULL,
            created_at TEXT NOT NULL
        )
        """)
        conn.commit()
        conn.close()

    def _init_dynamodb(self):
        try:
            self.dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)
            self.users_table = self.dynamodb.Table(f"{self.dynamodb_table_name}-users")
            self.logs_table = self.dynamodb.Table(f"{self.dynamodb_table_name}-logs")
        except Exception as e:
            print(f"Warning: DynamoDB initialization error: {e}. Falling back to SQLite.")
            self.db_mode = "sqlite"
            self._init_sqlite()

    def _seed_demo_data(self):
        if not self.get_user_by_email("demo@signbridge.ai"):
            self.create_user("user_demo_01", "demo@signbridge.ai", "Demo@1234", "user")
        if not self.get_user_by_email("admin@signbridge.ai"):
            self.create_user("user_admin_01", "admin@signbridge.ai", "Admin@1234", "admin")
        if not self.get_user_by_email("educator@signbridge.ai"):
            self.create_user("user_educator_01", "educator@signbridge.ai", "Educator@1234", "educator")

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        if self.db_mode == "sqlite":
            conn = self._get_sqlite_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            row = cursor.fetchone()
            conn.close()
            return dict(row) if row else None
        else:
            try:
                response = self.users_table.scan(
                    FilterExpression="email = :email",
                    ExpressionAttributeValues={":email": email}
                )
                items = response.get("Items", [])
                return items[0] if items else None
            except Exception:
                return None

    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        if self.db_mode == "sqlite":
            conn = self._get_sqlite_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            conn.close()
            return dict(row) if row else None
        else:
            try:
                response = self.users_table.get_item(Key={"id": user_id})
                return response.get("Item")
            except Exception:
                return None

    def create_user(self, user_id: str, email: str, password: str, role: str = "user") -> Dict[str, Any]:
        hashed_pw = get_password_hash(password)
        created_at = datetime.utcnow().isoformat()
        user_data = {"id": user_id, "email": email, "hashed_password": hashed_pw, "role": role, "created_at": created_at}
        if self.db_mode == "sqlite":
            conn = self._get_sqlite_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (id, email, hashed_password, role, created_at) VALUES (?, ?, ?, ?, ?)", (user_id, email, hashed_pw, role, created_at))
            conn.commit()
            conn.close()
        else:
            self.users_table.put_item(Item=user_data)
        return user_data

    def add_conversation_log(self, log_id: str, user_id: str, direction: str, input_data: str, output_text: str, confidence: float) -> Dict[str, Any]:
        created_at = datetime.utcnow().isoformat()
        log_item = {"id": log_id, "user_id": user_id, "direction": direction, "input_data": input_data, "output_text": output_text, "confidence": confidence, "created_at": created_at}
        if self.db_mode == "sqlite":
            conn = self._get_sqlite_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO conversation_logs (id, user_id, direction, input_data, output_text, confidence, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)", (log_id, user_id, direction, input_data, output_text, confidence, created_at))
            conn.commit()
            conn.close()
        else:
            self.logs_table.put_item(Item=log_item)
        return log_item

    def get_conversation_logs(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        if self.db_mode == "sqlite":
            conn = self._get_sqlite_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM conversation_logs WHERE user_id = ? ORDER BY created_at DESC LIMIT ?", (user_id, limit))
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
        else:
            try:
                response = self.logs_table.scan(FilterExpression="user_id = :uid", ExpressionAttributeValues={":uid": user_id})
                items = response.get("Items", [])
                items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
                return items[:limit]
            except Exception:
                return []

    def delete_conversation_logs(self, user_id: str) -> bool:
        if self.db_mode == "sqlite":
            conn = self._get_sqlite_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM conversation_logs WHERE user_id = ?", (user_id,))
            conn.commit()
            conn.close()
            return True
        else:
            try:
                logs = self.get_conversation_logs(user_id, limit=1000)
                for log in logs:
                    self.logs_table.delete_item(Key={"id": log["id"]})
                return True
            except Exception:
                return False

db_repo = DatabaseRepository()
