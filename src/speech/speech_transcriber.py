"""Run the speech stage and export successful Arabic responses."""
import csv
import logging
import time
from dataclasses import asdict
from pathlib import Path
from src.llm.llm_client import LLMClient
from src.preprocessing.audio_processor import AudioProcessor
from .speech_models import TranscriptionResult

class SpeechTranscriber:
    """Keep the text files consistent with the current CSV."""
    def __init__(self, client: LLMClient):
        self.client = client

    def run(self, tracks: list[Path], output: Path) -> list[TranscriptionResult]:
        folder = output / "transcripts"
        folder.mkdir(parents=True,exist_ok=True)
        for old in folder.glob("audio_*.txt"):
            old.unlink()
        rows = []
        with (output/"transcripts.csv").open("w",encoding="utf-8-sig",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=TranscriptionResult.__annotations__)
            writer.writeheader()
            for track in tracks:
                duration = AudioProcessor.duration(track)
                start = time.perf_counter()
                try:
                    result = self.client.transcribe_audio(track)
                except RuntimeError as exc:
                    logging.error("%s %s",track.name,exc)
                    continue
                lang = result["detected_language"]
                if not any(x in lang.lower() for x in ("arabic","العربية","عربي")) and lang.lower() != "ar":
                    logging.warning("Check language of %s",track.name)
                    continue
                row = TranscriptionResult(track.stem,round(duration,5),lang,"unavailable",
                    round(time.perf_counter()-start,5),self.client.model,result["transcription"])
                (folder/(track.stem+".txt")).write_text(row.transcription,encoding="utf8")
                writer.writerow(asdict(row))
                rows.append(row)
        return rows
