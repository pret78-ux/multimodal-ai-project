"""Metadata exported for each accepted recording."""
from dataclasses import dataclass

@dataclass
class TranscriptionResult:
    track_id: str
    duration_s: float
    detected_language: str
    model_size: str
    processing_time_s: float
    model: str
    transcription: str
