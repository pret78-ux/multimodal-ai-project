import pandas as pd
from src.vision.image_analyzer import ImageAnalyzer
from src.vision.image_annotator import ImageAnnotator

def run_vision():
    print("--- Running Vision Pipeline (Lana Hachem) ---")
    analyzer = ImageAnalyzer()
    df = analyzer.analyze_all()
    annotator = ImageAnnotator()
    count = annotator.draw_boxes()
    print(f"Extracted {len(df)} objects and saved {count} annotated images.")
    print(df["label"].value_counts())

if __name__ == "__main__":
    run_vision()
