import unittest

from src.text.text_analyzer import TextAnalyzer


class MockClient:

    def analyze_text(self, comments):
        return [
            {
                "comment_id": c["comment_id"],
                "sentiment": "neutral",
                "sentiment_score": 0.95,
                "entities": []
            }
            for c in comments
        ]


class TestTextAnalyzer(unittest.TestCase):

    def test_analyze(self):
        analyzer = TextAnalyzer(MockClient())

        comments = analyzer.load_comments()

        self.assertEqual(len(comments), 500)

        results = analyzer.analyze(comments[:5])

        self.assertEqual(len(results), 5)

        print("Text analysis test passed!")


if __name__ == "__main__":
    unittest.main()