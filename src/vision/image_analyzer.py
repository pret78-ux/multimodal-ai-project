import json, os, time
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
from src.vision.object_models import create_object_instance

load_dotenv()

class ImageAnalyzer:
    def __init__(self):
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        self.images_dir = "data/images"
        os.makedirs("outputs", exist_ok=True)
        with open("prompts/vision_prompt.txt", "r", encoding="utf-8") as f:
            self.prompt = f.read()

    def analyze_all(self):
        files = sorted([f for f in os.listdir(self.images_dir) if f.endswith(".jpg")])
        json_results, csv_rows = [], []

        for fname in files:
            print("Analyzing:", fname)
            img = Image.open(f"{self.images_dir}/{fname}")
            for _ in range(4):
                try:
                    res = self.client.models.generate_content(
                        model=self.model,
                        contents=[self.prompt, img],
                        config=types.GenerateContentConfig(temperature=0, response_mime_type="application/json"),
                    )
                    objs = [create_object_instance(x).to_dict() for x in json.loads(res.text)["objects"][:3]]
                    if len(objs) == 3:
                        img_id = fname.replace(".jpg", "")
                        json_results.append({"image_id": img_id, "objects": objs})
                        csv_rows.extend([{**o, "image_id": img_id} for o in objs])
                        break
                except Exception:
                    time.sleep(8)
                time.sleep(5)
            img.close()

        with open("outputs/image_objects.json", "w", encoding="utf-8") as f:
            json.dump(json_results, f, indent=2)
        df = pd.DataFrame(csv_rows)
        df.to_csv("outputs/image_objects.csv", index=False)
        return df
