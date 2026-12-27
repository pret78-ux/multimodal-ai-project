import json, os
import pandas as pd
from src.vision.object_models import DetectedObject, Person, make_class, create_object_instance
def test_object_classes():
    p = Person("Person", 0.95, [10, 20, 300, 400], "black", "large", "center")
    assert isinstance(p, DetectedObject)
    assert p.to_dict()["color"] == "black"
    MicClass = make_class("microphone")
    m = MicClass("Microphone", 0.9, [50, 50, 150, 150], "grey", "small", "left")
    assert m.__class__.__name__ == "Microphone"
    assert isinstance(m, DetectedObject)
def test_create_instance():
    sample = {"label": "laptop", "confidence": 0.88, "bbox": [100, 100, 300, 300], "color": "silver", "size": "medium", "position": "right"}
    obj = create_object_instance(sample)
    assert obj.label == "Laptop"
    assert obj.position == "right"
def test_vision_outputs():
    assert os.path.exists("outputs/image_objects.json")
    assert os.path.exists("outputs/image_objects.csv")
    with open("outputs/image_objects.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) == 10
    for item in data:
        assert len(item["objects"]) == 3
    df = pd.read_csv("outputs/image_objects.csv")
    assert len(df) == 30
