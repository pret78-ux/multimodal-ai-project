"""Read-only check of the archived run. Uses only the Python standard library."""
import csv
import hashlib
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def verify(root: Path = ROOT) -> list[Path]:
    """Check WAV formats, distinct audio, transcript pairs and usage records."""
    with (root/'outputs/transcripts.csv').open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    with (root/'logs/api_usage.csv').open(encoding='utf8') as f:
        ok = [x for x in csv.DictReader(f) if x['modality']=='speech' and x['status']=='ok']
    if len(rows)<5 or len(ok)<len(rows):
        raise ValueError("Missing transcripts or successful request records")
    paths, seen = [],set()
    for row in rows:
        name = row['track_id']
        path = root/'data/audio'/f'{name}.wav'
        txt = (root/'outputs/transcripts'/f'{name}.txt').read_text(encoding='utf8')
        with wave.open(str(path)) as f:
            length = f.getnframes()/f.getframerate()
            data = f.readframes(f.getnframes())
            if (f.getframerate(),f.getnchannels(),f.getsampwidth())!=(16000,1,2) or len(data)!=2*f.getnframes():
                raise ValueError(f"Invalid WAV {name}")
        digest = hashlib.sha256(data).digest()
        if digest in seen or not any(data) or not 30<=length<=300 or abs(length-float(row['duration_s']))>.001:
            raise ValueError(f"Duplicate, silent or invalid duration for {name}")
        if txt!=row['transcription'] or not txt.strip() or row['detected_language']!='Arabic':
            raise ValueError(f"Transcript mismatch for {name}")
        seen.add(digest)
        paths.append(path)
        print(f"{name}  {length:.2f} seconds  OK")
    print(f"Verified {len(paths)} distinct WAVs and matching transcript files. No API requests.")
    return paths

if __name__=='__main__':
    verify()
