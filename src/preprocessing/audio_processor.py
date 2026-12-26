"""Decode locally with FFmpeg and measure the actual PCM length."""
import hashlib
import logging
import subprocess
import wave
from pathlib import Path

class AudioProcessor:
    """Reject duplicates, unsuitable lengths and silent recordings."""
    @staticmethod
    def duration(path: Path) -> float:
        with wave.open(str(path)) as f:
            if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (16000,1,2):
                raise ValueError("Expected mono 16-bit 16 kHz WAV")
            return f.getnframes()/16000

    def prepare(self, raw: Path, dest: Path) -> list[Path]:
        dest.mkdir(parents=True,exist_ok=True)
        seen, files = set(), []
        for video in sorted(raw.glob("*.mp4")):
            tmp = dest/"candidate.wav"
            result = subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",str(video),
                "-map","0:a:0","-t","301","-ac","1","-ar","16000","-c:a","pcm_s16le",str(tmp)],
                stderr=subprocess.PIPE)
            if result.returncode or not 30 <= self.duration(tmp) <= 300:
                logging.warning("Unusable or out of duration range %s",video.name)
                tmp.unlink(missing_ok=True)
                continue
            with wave.open(str(tmp)) as f:
                pcm = f.readframes(f.getnframes())
            key = hashlib.sha256(pcm).digest()
            if key in seen or not any(pcm):
                tmp.unlink()
                continue
            seen.add(key)
            path = dest / video.with_suffix(".wav").name.replace("video_","audio_")
            tmp.replace(path)
            files.append(path)
        return files
