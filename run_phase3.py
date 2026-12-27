from src.preprocessing.image_processor import ImageProcessor

processor = ImageProcessor()
df = processor.process_all()

print(f"\nPhase 3 Complete! Total clean images in data/images/: {len(df)}")
print(df[["image_id", "clean_filename", "account", "width", "height"]])
