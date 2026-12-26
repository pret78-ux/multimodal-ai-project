import json, os
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
from src.vision.object_models import create_object_instance
from src.vision.image_annotator import ImageAnnotator
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
img = Image.open("data/images/image_008.jpg")
res = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=["Find 3 physical objects in this image and give accurate bounding boxes [ymin, xmin, ymax, xmax] between 0 and 1000 (do not use [0,0,100,100]). Return JSON with 'objects' list: label, confidence, bbox, color, size, position.", img],
    config=types.GenerateContentConfig(temperature=0.3, response_mime_type="application/json"),
)
img.close()
new_objs = [create_object_instance(x).to_dict() for x in json.loads(res.text)["objects"][:3]]
with open("outputs/image_objects.json", "r", encoding="utf-8") as f:
    data = json.load(f)
csv_rows = []
for item in data:
    if item["image_id"] == "image_008":
        for o in new_objs:
            o["image_id"] = "image_008"
        item["objects"] = new_objs
    for o in item["objects"]:
        csv_rows.append(o)
with open("outputs/image_objects.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
pd.DataFrame(csv_rows).to_csv("outputs/image_objects.csv", index=False)
ImageAnnotator().draw_boxes()
print("Done! New boxes for image_008:", [o["bbox"] for o in new_objs])
