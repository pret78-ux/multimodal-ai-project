import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
APIFY_TOKEN = os.getenv("APIFY_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

TEMPERATURE = 0
MAX_RETRIES = 3
BATCH_SIZE = 10

MIN_COMMENTS = 500
MIN_IMAGES = 10
MIN_AUDIO_TRACKS = 5
OBJECTS_PER_IMAGE = 3
AUDIO_SAMPLE_RATE = 16000

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
PROMPTS_DIR = BASE_DIR / "prompts"
CACHE_DIR = BASE_DIR / "cache"
LOGS_DIR = BASE_DIR / "logs"

# Compatibility settings for Speech pipeline
ROOT = BASE_DIR
MIN_TRACKS = MIN_AUDIO_TRACKS
SEED = 42
ACTOR = "apify/instagram-reel-scraper"

def reel_link(url=""):
    return url

