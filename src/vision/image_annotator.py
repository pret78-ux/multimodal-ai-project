import json, os
from PIL import Image, ImageDraw
class ImageAnnotator:
    def __init__(self):
        self.images_dir = "data/images"
        self.json_path = "outputs/image_objects.json"
        self.out_dir = "outputs/annotated"
        os.makedirs(self.out_dir, exist_ok=True)
        self.colors = ["red", "green", "blue"]
    def draw_boxes(self):
        with open(self.json_path, "r", encoding="utf-8") as f:
            records = json.load(f)
        for item in records:
            img_id = item["image_id"]
            img = Image.open(f"{self.images_dir}/{img_id}.jpg").convert("RGB")
            draw = ImageDraw.Draw(img)
            w, h = img.size
            color_index = 0
            for obj in item["objects"]:
                ymin, xmin, ymax, xmax = obj["bbox"]
                left = int(xmin * w / 1000)
                top = int(ymin * h / 1000)
                right = int(xmax * w / 1000)
                bottom = int(ymax * h / 1000)
                color = self.colors[color_index]
                color_index = color_index + 1
                draw.rectangle([left, top, right, bottom], outline=color, width=4)
                label_text = obj["label"] + " - " + obj["color"]
                draw.text((left + 5, top + 5), label_text, fill=color)
            img.save(f"{self.out_dir}/{img_id}_annotated.jpg")
            img.close()
        return len(records)
