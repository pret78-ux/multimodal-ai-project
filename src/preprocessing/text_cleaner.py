import pandas as pd
import re
from pathlib import Path


class TextCleaner:
    """Clean and prepare Arabic Instagram comments."""

    def clean_text(self, text: str) -> str:

        # Remove URLs
        text = re.sub(r"https?://\S+|www\.\S+", "", text)

        # Remove email addresses
        text = re.sub(r"\S+@\S+\.\S+", "", text)

        # Remove usernames and mentions
        text = re.sub(r"@[\w.]+", "", text)

        # Remove possible phone numbers
        text = re.sub(r"(?<!\w)\+?\d[\d\s-]{7,}\d", "", text)

        # Remove Arabic diacritics
        text = re.sub(r"[\u064B-\u065F\u0670]", "", text)

        # Normalize Arabic letters
        text = re.sub(r"[أإآٱ]", "ا", text)
        text = text.replace("ى", "ي")

        # Remove Tatweel
        text = text.replace("ـ", "")

        # Remove extra spaces
        text = re.sub(r"\s+", " ", text).strip()

        return text

    def is_arabic(self, text: str) -> bool:

        arabic = len(re.findall(r"[\u0621-\u064A]", text))
        letters = sum(char.isalpha() for char in text)

        return (
            letters > 0
            and arabic >= 2
            and arabic / letters >= 0.60
        )

    def process(self):

        df = pd.read_csv(
            "data/raw/comments_raw.csv",
            dtype=str,
            keep_default_na=False
        )

        print("Original comments:", len(df))

        # Clean comments
        df["text"] = df["text"].apply(self.clean_text)

        # Remove empty comments
        df = df[df["text"] != ""]

        # Keep predominantly Arabic comments
        df = df[df["text"].apply(self.is_arabic)]

        # Remove duplicates
        df = df.drop_duplicates(subset=["comment_id"])
        df = df.drop_duplicates(subset=["text"])

        print("Valid candidates:", len(df))

        # Select exactly 500 comments
        if len(df) < 500:
            print("Not enough valid comments.")
            return

        df = df.sample(n=500, random_state=42)
        df = df.reset_index(drop=True)

        # Replace original comment IDs
        df["comment_id"] = [
            f"C{i:04d}" for i in range(1, 501)
        ]

        # Save cleaned data
        path = Path("data/comments.csv")
        path.parent.mkdir(parents=True, exist_ok=True)

        df.to_csv(path, index=False, encoding="utf-8-sig")

        print("Final comments:", len(df))
        print("Unique comments:", df["text"].nunique())
        print("Saved to:", path)


if __name__ == "__main__":
    cleaner = TextCleaner()
    cleaner.process()
