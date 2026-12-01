import json
import os
import re
from typing import Dict, Any, Optional
from backend.config import BASE_DIR

class PhraseMatcher:
    def __init__(self):
        self.phrases_path = BASE_DIR / "backend" / "data" / "phrases.json"
        self.emergency_path = BASE_DIR / "backend" / "data" / "emergency_phrases.json"
        self.phrases = self._load_json(self.phrases_path)
        self.emergency_phrases = self._load_json(self.emergency_path)

    def _load_json(self, path) -> list:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                try:
                    return json.load(f)
                except Exception:
                    return []
        return []

    def normalize_text(self, text: str) -> str:
        if not text:
            return ""
        # Lowercase, strip punctuation, normalize spaces
        cleaned = re.sub(r'[^\w\s]', '', text.lower())
        return " ".join(cleaned.split())

    def match_phrase(self, query: str) -> Dict[str, Any]:
        norm_query = self.normalize_text(query)
        if not norm_query:
            return {
                "matched": False,
                "query": query,
                "result": None,
                "message": "Sorry, this phrase is not currently available in our supported sign vocabulary."
            }

        all_items = self.phrases + self.emergency_phrases

        # 1. Exact match on display_text or id
        for item in all_items:
            disp = self.normalize_text(item.get("display_text", ""))
            item_id = self.normalize_text(item.get("id", ""))
            if norm_query == disp or norm_query == item_id:
                return {
                    "matched": True,
                    "query": query,
                    "result": item,
                    "message": f"Matched phrase: {item.get('display_text')}"
                }

        # 2. Synonym match
        for item in all_items:
            synonyms = item.get("synonyms", [])
            for syn in synonyms:
                if norm_query == self.normalize_text(syn):
                    return {
                        "matched": True,
                        "query": query,
                        "result": item,
                        "message": f"Matched synonym for: {item.get('display_text')}"
                    }

        # 3. Controlled partial / substring match
        for item in all_items:
            disp = self.normalize_text(item.get("display_text", ""))
            if disp in norm_query or norm_query in disp:
                return {
                    "matched": True,
                    "query": query,
                    "result": item,
                    "message": f"Matched similar phrase: {item.get('display_text')}"
                }
            for syn in item.get("synonyms", []):
                norm_syn = self.normalize_text(syn)
                if norm_syn in norm_query or norm_query in norm_syn:
                    return {
                        "matched": True,
                        "query": query,
                        "result": item,
                        "message": f"Matched partial synonym for: {item.get('display_text')}"
                    }

        # 4. Unmatched
        return {
            "matched": False,
            "query": query,
            "result": None,
            "message": "Sorry, this phrase is not currently available in our supported sign vocabulary."
        }

phrase_matcher = PhraseMatcher()
