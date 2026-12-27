import unittest

from pydantic import ValidationError
from src.text.text_analyzer import TextAnalyzer
from src.text.text_models import TextAnalysisResult


class MockClient:

    def __init__(self):
        self.batches = []

    def analyze_text(self, comments):
        self.batches.append(len(comments))

        return [
            {
                "comment_id": c["comment_id"],
                "sentiment": "neutral",
                "sentiment_score": 0.9,
                "entities": []
            }
            for c in comments
        ]


class TestTextAnalyzer(unittest.TestCase):

    def test_dataset(self):
        analyzer = TextAnalyzer(MockClient())
        comments = analyzer.load_comments()

        self.assertEqual(len(comments), 500)

        ids = {c["comment_id"] for c in comments}
        self.assertEqual(len(ids), 500)

    def test_batching(self):
        client = MockClient()
        analyzer = TextAnalyzer(client, batch_size=10)

        comments = [
            {"comment_id": str(i), "text": "مرحبا"}
            for i in range(25)
        ]

        results = analyzer.analyze(comments)

        self.assertEqual(len(results), 25)
        self.assertEqual(client.batches, [10, 10, 5])

    def test_invalid_sentiment(self):
        with self.assertRaises(ValidationError):
            TextAnalysisResult(
                comment_id="C0001",
                sentiment="unknown",
                sentiment_score=0.9,
                entities=[]
            )

    def test_invalid_score(self):
        with self.assertRaises(ValidationError):
            TextAnalysisResult(
                comment_id="C0001",
                sentiment="positive",
                sentiment_score=1.5,
                entities=[]
            )

    def test_invalid_entity(self):
        with self.assertRaises(ValidationError):
            TextAnalysisResult(
                comment_id="C0001",
                sentiment="positive",
                sentiment_score=0.9,
                entities=[
                    {"text": "لبنان", "type": "UNKNOWN"}
                ]
            )

    def test_empty_comments(self):
        client = MockClient()
        analyzer = TextAnalyzer(client)

        self.assertEqual(analyzer.analyze([]), [])
        self.assertEqual(client.batches, [])


if __name__ == "__main__":
    unittest.main()
    