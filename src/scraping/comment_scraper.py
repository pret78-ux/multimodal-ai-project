import os
import csv
import re
from pathlib import Path
from dotenv import load_dotenv
from apify_client import ApifyClient


class CommentScraper:
    """Collect Instagram comments using Apify."""

    def __init__(self):
        load_dotenv()
        self.client = ApifyClient(os.getenv("APIFY_TOKEN"))

    def scrape_comments(self, post_url: str, limit: int = 700):
        run_input = {
            "directUrls": [post_url],
            "resultsLimit": limit
        }

        run = self.client.actor(
            "laptime/instagram-comments-scraper"
        ).call(run_input=run_input)

        comments = []

        for item in self.client.dataset(
            run.default_dataset_id
        ).iterate_items():

            text = item.get("text", "")

            # Keep comments containing Arabic letters
            if re.search(r"[\u0621-\u064A]", text):
                comments.append({
                    "comment_id": item.get("id"),
                    "post_id": post_url.split("/")[-2],
                    "text": text,
                    "date": item.get("timestamp"),
                    "likes": item.get("likesCount")
                })

        return comments

    def save_to_csv(self, comments):
        path = Path("data/raw/comments_raw.csv")
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8-sig",
                       newline="") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "comment_id", "post_id",
                    "text", "date", "likes"
                ]
            )

            writer.writeheader()
            writer.writerows(comments)

        print(f"Arabic comments collected: {len(comments)}")
        print(f"CSV saved to: {path}")


if __name__ == "__main__":
    scraper = CommentScraper()

    comments = scraper.scrape_comments(
    "https://www.instagram.com/reel/DKAAd5IIs00/",
    1500
)

    scraper.save_to_csv(comments)