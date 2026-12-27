"""OOP classes for detected objects (Phase 4)"""
class DetectedObject:
    def __init__(self, label, confidence, bbox, color, size, position):
        self.label = label
        self.confidence = float(confidence)
        self.bbox = bbox
        self.color = color
        self.size = size
        self.position = position
    def __repr__(self):
        return f"{self.__class__.__name__}({self.label}, {self.color}, {self.size}, {self.position})"
    def to_dict(self):
        return {
            "label": self.label,
            "class_type": self.__class__.__name__,
            "confidence": self.confidence,
            "bbox": self.bbox,
            "color": self.color,
            "size": self.size,
            "position": self.position,
        }
class Person(DetectedObject):
    pass
class Car(DetectedObject):
    pass
def make_class(label):
    return type(label.capitalize(), (DetectedObject,), {})
def create_object_instance(data):
    label = str(data.get("label", "Object")).strip().capitalize()
    cls = Person if label == "Person" else (Car if label == "Car" else make_class(label))
    return cls(label, data.get("confidence", 0.9), data.get("bbox", [0, 0, 100, 100]), data.get("color", "unknown"), data.get("size", "medium"), data.get("position", "center"))
