"""Shared Gemini REST client with replaceable transport for offline tests."""
import base64
import json
import mimetypes
import os
import re
import time
import uuid
from pathlib import Path
from typing import Callable
import httpx
from config import ROOT
from .cache_manager import CacheManager
from .response_validator import ResponseValidator
from .usage_tracker import UsageTracker

class LLMClient:
    """Use one selected model across all three tasks."""
    def __init__(self, model: str = "", root: Path = ROOT, send: Callable | None = None):
        self.model = model or os.getenv("GEMINI_MODEL","")
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", self.model):
            raise ValueError("Set GEMINI_MODEL to a model ID without models/")
        self.send = send or self._post
        self.cache = CacheManager(root / "cache")
        self.tracker = UsageTracker(root / "logs/api_usage.csv")

    def _post(self, body: dict) -> dict:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("Missing GEMINI_API_KEY")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        response = httpx.post(url, headers={"x-goog-api-key": key}, json=body, timeout=180)
        response.raise_for_status()
        return response.json()

    def _run(self, kind: str, expected: list | str, payload: bytes, mime: str = "") -> dict | list:
        prompt = (ROOT / f"prompts/{kind}_prompt.txt").read_text(encoding="utf8")
        prompt += "\nExpected ID(s) " + json.dumps(expected, ensure_ascii=False)
        path = self.cache.path(kind, self.model, prompt, payload)
        parts = [{"text":prompt}]
        if mime:
            parts.append({"inlineData":{"mimeType":mime,"data":base64.b64encode(payload).decode()}})
        else:
            parts.append({"text":payload.decode()})
        body = {"contents":[{"role":"user","parts":parts}],
                "generationConfig":{"temperature":0,"responseMimeType":"application/json"}}
        if kind == "speech":
            body["generationConfig"]["responseSchema"] = {
                "type":"OBJECT", "required":["track_id","transcription","detected_language"],
                "properties":{"track_id":{"type":"STRING","enum":[expected]},
                              "transcription":{"type":"STRING"},
                              "detected_language":{"type":"STRING"}}}
        if path.exists():
            try:
                result = json.loads(path.read_text(encoding="utf8"))
                ResponseValidator.check(kind, result, expected)
            except (KeyError, ValueError, TypeError):
                path.unlink()
            else:
                self.tracker.record(self.model,kind,uuid.uuid4().hex,{},0,"ok",True)
                return result
        for attempt in range(4):
            start = time.monotonic()
            status, response = "error", {}
            try:
                response = self.send(body)
                raw = response["candidates"][0]["content"]["parts"]
                result = json.loads("".join(p["text"] for p in raw if not p.get("thought")))
                ResponseValidator.check(kind, result, expected)
                self.cache.write(path, result)
                status = "ok"
                return result
            except httpx.HTTPStatusError as e:
                code = e.response.status_code
                status = f"http_{code}"
                if code not in (408,429,500,502,503,504):
                    raise
            except httpx.TransportError:
                status = "network"
            except (KeyError, IndexError, ValueError, TypeError):
                status = "invalid"
            finally:
                self.tracker.record(self.model,kind,uuid.uuid4().hex,response,
                                    time.monotonic()-start,status,False)
            if attempt < 3:
                time.sleep(2**attempt)
        raise RuntimeError(f"{kind} failed after four attempts ({status})")

    def analyze_text(self, comments: list[dict]) -> list[dict]:
        """Submit a batch with unique comment_id values and text."""
        ids = [c["comment_id"] for c in comments]
        if not ids or len(set(ids)) != len(ids):
            raise ValueError("Need unique IDs")
        return self._run("text", ids, json.dumps(comments,ensure_ascii=False).encode())

    def analyze_image(self, image_path: Path) -> dict:
        """Return normalized boxes for three objects."""
        p = Path(image_path)
        return self._run("vision",p.stem,p.read_bytes(),mimetypes.guess_type(p.name)[0] or "image/jpeg")

    def transcribe_audio(self, audio_path: Path) -> dict:
        """Transcribe a prepared WAV file."""
        p = Path(audio_path)
        return self._run("speech",p.stem,p.read_bytes(),"audio/wav")
