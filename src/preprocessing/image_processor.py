import os
import pandas as pd
from PIL import Image

class ImageProcessor:
    def __init__(self):
        self.raw_dir = "data/raw/images"
        self.clean_dir = "data/images"
        self.raw_csv = "data/raw/images_metadata.csv"
        self.clean_csv = "data/images_clean_log.csv"
        os.makedirs(self.clean_dir, exist_ok=True)

    def process_all(self) -> pd.DataFrame:
        existing_files = sorted(os.listdir(self.raw_dir))
        meta_df = pd.DataFrame()
        if os.path.exists(self.raw_csv):
            meta_df = pd.read_csv(self.raw_csv)
            meta_df = meta_df[meta_df["filename"].isin(existing_files)]
            meta_df.to_csv(self.raw_csv, index=False, encoding="utf-8-sig")

        clean_rows = []
        seen_sizes = []
        count = 0

        for fname in existing_files:
            raw_path = f"{self.raw_dir}/{fname}"
            try:
                img = Image.open(raw_path)
                img = img.convert("RGB")
                width, height = img.size

                if width < 300 or height < 300:
                    img.close()
                    continue

                file_size = os.path.getsize(raw_path)
                if (width, height, file_size) in seen_sizes:
                    img.close()
                    continue
                seen_sizes.append((width, height, file_size))

                count += 1
                new_name = f"image_{count:03d}.jpg"
                clean_path = f"{self.clean_dir}/{new_name}"
                img.save(clean_path, "JPEG", quality=95)
                img.close()

                account = ""
                post_url = ""
                if not meta_df.empty and fname in meta_df["filename"].values:
                    row_info = meta_df[meta_df["filename"] == fname].iloc[0]
                    account = row_info.get("account", "")
                    post_url = row_info.get("post_url", "")

                clean_rows.append({
                    "image_id": f"image_{count:03d}",
                    "clean_filename": new_name,
                    "raw_filename": fname,
                    "account": account,
                    "post_url": post_url,
                    "width": width,
                    "height": height,
                })
                print(f"Cleaned & saved: {new_name} ({width}x{height})")

            except Exception as e:
                print(f"Skipped invalid image {fname}: {e}")

        clean_df = pd.DataFrame(clean_rows)
        clean_df.to_csv(self.clean_csv, index=False, encoding="utf-8-sig")
        return clean_df
