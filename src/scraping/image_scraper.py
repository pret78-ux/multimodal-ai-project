import os
import requests
import pandas as pd
from PIL import Image
from src.scraping.apify_client import ApifyScraper


class ImageScraper:
    def __init__(self, scraper: ApifyScraper):
        self.scraper = scraper
        self.raw_dir = "data/raw/images"
        self.csv_path = "data/raw/images_metadata.csv"
        os.makedirs(self.raw_dir, exist_ok=True)

    def fetch_from_urls(self, raw_urls: list) -> pd.DataFrame:
        clean_urls = [url.split("?")[0] for url in raw_urls]

        run_input = {
            "directUrls": clean_urls,
            "resultsType": "details",
            "resultsLimit": 20,
        }
        items = self.scraper.run_actor("apify/instagram-scraper", run_input)

        rows = []
        img_count = 0

        for item in items:
            post_code = item.get("shortCode", "post")
            caption = str(item.get("caption", ""))
            post_url = item.get("url", "").split("?")[0]

            urls = item.get("images")
            if not urls and item.get("displayUrl"):
                urls = [item.get("displayUrl")]
            if not urls:
                continue

            for idx, img_url in enumerate(urls):
                try:
                    response = requests.get(img_url, timeout=15)
                    if response.status_code == 200:
                        img_count += 1
                        filename = f"raw_{img_count:02d}_{post_code}_{idx + 1}.jpg"
                        filepath = f"{self.raw_dir}/{filename}"

                        with open(filepath, "wb") as f:
                            f.write(response.content)

                        img = Image.open(filepath)
                        width, height = img.size
                        img.close()

                        rows.append({
                            "filename": filename,
                            "account": item.get("ownerUsername", ""),
                            "post_url": post_url,
                            "width": width,
                            "height": height,
                            "caption": caption[:100].replace("\n", " "),
                        })
                        print(f"Saved: {filename}")
                except Exception as e:
                    print(f"Skipped: {e}")

        df = pd.DataFrame(rows)
        df.to_csv(self.csv_path, index=False, encoding="utf-8-sig")
        return df
