"""Check identifiers, counts and model output before caching."""
def require(ok: bool) -> None:
    if not ok:
        raise ValueError("Invalid response field or identifier")

def string(x: object) -> bool:
    return isinstance(x, str) and bool(x.strip())

def score(x: object) -> bool:
    return type(x) in (int, float) and 0 <= x <= 1

class ResponseValidator:
    """Enforce one contract for each modality."""
    @staticmethod
    def check(kind: str, data: dict | list, expected: str | list) -> None:
        if kind == "speech":
            require(data["track_id"] == expected and string(data["transcription"])
                    and string(data["detected_language"]))
        elif kind == "vision":
            objects = data["objects"]
            require(data["image_id"] == expected and isinstance(objects, list) and len(objects) == 3)
            boxes = set()
            for obj in objects:
                box = obj["bbox"]
                require(isinstance(box, list) and all(type(x) is int for x in box))
                l, t, r, b = box
                require(0 <= l < r <= 1000 and 0 <= t < b <= 1000)
                boxes.add(tuple(box))
                require(score(obj["confidence"]) and string(obj["label"]) and string(obj["color"]))
                require(obj["size"] in ("small","medium","large")
                        and obj["position"] in ("left","center","right"))
            require(len(boxes) == 3)
        else:
            require(isinstance(data, list) and len(data) == len(expected)
                    and {o["comment_id"] for o in data} == set(expected))
            for obj in data:
                require(obj["sentiment"] in ("positive","neutral","negative")
                        and score(obj["sentiment_score"]) and isinstance(obj["entities"], list))
                for entity in obj["entities"]:
                    require(string(entity["text"]) and entity["type"] in ("PER","LOC","ORG"))
