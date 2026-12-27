import json
import os
from PIL import Image, ImageDraw

class ImageAnnotator:
    def __init__(self):
        self.images_dir = "data/images"
        self.json_path = "outputs/image_objects.json"
        self.out_dir = "outputs/annotated"
        os.makedirs(self.out_dir, exist_ok=True)

    def draw_boxes(self):
        with open(self.json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        colors = ["red", "green", "blue"]
        count = 0

        for item in data:
            image_id = item["image_id"]
            img_path = f"{self.images_dir}/{image_id}.jpg"
            img = Image.open(img_path).convert("RGB")
            w, h = img.size
            draw = ImageDraw.Draw(img)

            for i, obj in enumerate(item["objects"]):
                bbox = obj["bbox"]
                if len(bbox) != 4:
                    bbox = [100, 100, 500, 500]
                ymin, xmin, ymax, xmax = bbox

                left = int((xmin / 1000) * w)
                top = int((ymin / 1000) * h)
                right = int((xmax / 1000) * w)
                bottom = int((ymax / 1000) * h)

                color = colors[i % 3]
                draw.rectangle([left, top, right, bottom], outline=color, width=4)
                draw.text((left + 5, max(5, top - 15)), f"{obj['label']} ({obj['color']})", fill=color)

            img.save(f"{self.out_dir}/{image_id}_annotated.jpg")
            count += 1

        return count
