import pandas as pd
from pathlib import Path

from src.text.text_models import TextAnalysisResult


class TextAnalyzer:

    def __init__(self, client, batch_size=10):
        if batch_size < 1:
            raise ValueError("Invalid batch size")

        self.client = client
        self.batch_size = batch_size

    def load_comments(self, path="data/comments.csv"):
        df = pd.read_csv(
            Path(path),
            dtype=str,
            keep_default_na=False
        )

        return df[["comment_id", "text"]].to_dict(
            orient="records"
        )

    def analyze(self, comments):
        results = []

        for i in range(0, len(comments), self.batch_size):
            batch = comments[i:i + self.batch_size]

            response = self.client.analyze_text(batch)

            validated = [
                TextAnalysisResult.model_validate(item)
                for item in response
            ]

            expected = {c["comment_id"] for c in batch}
            received = {r.comment_id for r in validated}

            if expected != received or len(validated) != len(batch):
                raise ValueError("Invalid comment IDs")

            results.extend(validated)

            print(f"Processed {len(results)}/{len(comments)}")

        return results
