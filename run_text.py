import json
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

from src.llm.llm_client import LLMClient
from src.text.text_analyzer import TextAnalyzer


def main(client=None):
    load_dotenv()

    if client is None:
        client = LLMClient()

    analyzer = TextAnalyzer(client, batch_size=10)

    comments = analyzer.load_comments()

    if len(comments) != 500:
        raise ValueError("Expected 500 comments")

    texts = {c["comment_id"]: c["text"] for c in comments}

    if len(texts) != 500:
        raise ValueError("Duplicate comment IDs")

    results = analyzer.analyze(comments)

    rows = [
        {
            "comment_id": r.comment_id,
            "text": texts[r.comment_id],
            "sentiment": r.sentiment,
            "sentiment_score": r.sentiment_score,
            "entities": json.dumps(
                [e.model_dump() for e in r.entities],
                ensure_ascii=False
            )
        }
        for r in results
    ]

    Path("outputs").mkdir(exist_ok=True)

    df = pd.DataFrame(rows)
    df.to_csv("outputs/text_results.csv",
              index=False, encoding="utf-8-sig")

    print("Total analyzed:", len(df))
    print("Results saved successfully!")


if __name__ == "__main__":
    main() 