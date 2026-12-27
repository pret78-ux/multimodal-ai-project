"""Jean's entry point. Import run() from the team CLI to reuse its client."""
import argparse
import csv
import logging
import tempfile
import random
from pathlib import Path
from config import ROOT, SEED, MIN_TRACKS
from src.llm.llm_client import LLMClient
from src.preprocessing.audio_processor import AudioProcessor
from src.scraping.video_scraper import VideoScraper
from src.speech.speech_transcriber import SpeechTranscriber

def run(client: LLMClient, root: Path = ROOT, minimum: int = MIN_TRACKS, prepared: list[Path] | None = None) -> None:
    """Reuse local downloads, classify language and check minimum coverage."""
    random.seed(SEED)
    tracks = prepared if prepared is not None else AudioProcessor().prepare(root/"data/raw/videos",root/"data/audio")
    if len(tracks) < minimum:
        raise ValueError(f"Only {len(tracks)} usable tracks. Need {minimum}.")
    output = root/"outputs"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as work:
        stage = Path(work)
        rows = SpeechTranscriber(client).run(tracks,stage)
        if len(rows) < minimum:
            raise ValueError("Insufficient Arabic transcripts. Previous results preserved.")
        folder = output/"transcripts"
        folder.mkdir(exist_ok=True)
        for path in (stage/"transcripts").glob("*.txt"):
            path.replace(folder/path.name)
        (stage/"transcripts.csv").replace(output/"transcripts.csv")
        accepted = {row.track_id for row in rows}
        for old in folder.glob("audio_*.txt"):
            if old.stem not in accepted:
                old.unlink()
    with client.tracker.path.open(encoding="utf8") as f:
        log = list(csv.DictReader(f))
    invalid = sum(x["status"] == "invalid" for x in log)
    costs = [x["estimated_usd"] for x in log]
    total = f"${sum(map(float,costs)):.6f}" if all(costs) else "unavailable"
    logging.info("Arabic candidates %d, cumulative invalid responses %d, estimated API cost %s",
                 len(rows),invalid,total)

    print("Listen to each clip and verify the transcript before submission.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect",type=Path,help="Run Apify on a text file of public URLs")
    parser.add_argument("--pilot",action="store_true",help="Permit one clip for testing")
    parser.add_argument("--download-only",action="store_true")
    parser.add_argument("--from-wav",action="store_true",help="Send the five archived WAVs to Gemini")
    args = parser.parse_args()
    from verify_delivery import verify
    import os
    if args.from_wav and (args.collect or args.download_only or args.pilot):
        parser.error("Use --from-wav separately")
    work = ROOT/"runs"/("wav" if args.from_wav else "instagram")
    if not args.collect and not args.from_wav and not any((work/"data/raw/videos").glob("*.mp4")):
        verify()
        print("No fresh MP4s. Use --from-wav for live transcription or --collect to download.")
        raise SystemExit(0)
    if not args.download_only and not os.getenv("GEMINI_API_KEY"):
        parser.error("Set GEMINI_API_KEY before live transcription")
    client = None if args.download_only else LLMClient(root=work)

    (work/"logs").mkdir(exist_ok=True)
    errors = logging.FileHandler(work/"logs/errors.log",encoding="utf8")
    errors.setLevel(logging.WARNING)
    logging.basicConfig(level=logging.INFO,handlers=[errors,logging.StreamHandler(),
        logging.FileHandler(work/"logs/pipeline.log",encoding="utf8")])
    for name in ("httpx","httpcore","apify_client"):
        logging.getLogger(name).setLevel(logging.WARNING)
    if args.collect:
        VideoScraper().collect(args.collect,work/"data/raw/videos")
    if not args.download_only:
        run(client, root=work, minimum=1 if args.pilot else MIN_TRACKS, prepared=verify() if args.from_wav else None)
