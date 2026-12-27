from src.vision.image_analyzer import ImageAnalyzer
analyzer = ImageAnalyzer()
df = analyzer.analyze_all()
print(df[["image_id", "label", "color", "size", "position"]])
