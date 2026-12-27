import json
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from collections import Counter


class TextStatistics:

    def __init__(self):
        self.df = pd.read_csv("outputs/text_results.csv")

        Path("outputs/figures").mkdir(
            parents=True, exist_ok=True
        )

        Path("outputs/tables").mkdir(
            parents=True, exist_ok=True
        )

    def sentiment_chart(self):
        counts = self.df["sentiment"].value_counts().reindex(
            ["positive", "neutral", "negative"],
            fill_value=0
        )

        ax = counts.plot(
            kind="bar",
            color=["#2E8B57", "#999999", "#D9534F"]
        )

        ax.bar_label(ax.containers[0])

        plt.title("Sentiment Distribution")
        plt.xlabel("Sentiment")
        plt.ylabel("Number of Comments")
        plt.xticks(rotation=0)
        plt.tight_layout()

        plt.savefig(
            "outputs/figures/sentiment_distribution.png",
            dpi=300
        )

        plt.close()

        print(counts)

    def top_entities(self):
        counters = {
            "PER": Counter(),
            "LOC": Counter(),
            "ORG": Counter()
        }

        for value in self.df["entities"]:
            for entity in json.loads(value):
                counters[entity["type"]][entity["text"]] += 1

        rows = []

        for entity_type, counter in counters.items():
            for name, count in counter.most_common(10):
                rows.append({
                    "type": entity_type,
                    "entity": name,
                    "count": count
                })

        pd.DataFrame(
            rows, columns=["type", "entity", "count"]
        ).to_csv(
            "outputs/tables/top_entities.csv",
            index=False,
            encoding="utf-8-sig"
        )

        print("Top entities saved successfully")

    def invalid_responses(self):
        path = Path("logs/api_usage.csv")

        if not path.exists():
            print("API usage log unavailable")
            return

        logs = pd.read_csv(path)

        if not {"modality", "status"}.issubset(logs.columns):
            print("Invalid response count unavailable")
            return

        text_logs = logs[logs["modality"] == "text"]
        invalid = (text_logs["status"] == "invalid").sum()

        print("Invalid text API responses:", invalid)

    def run(self):
        self.sentiment_chart()
        self.top_entities()
        self.invalid_responses()


if __name__ == "__main__":
    statistics = TextStatistics()
    statistics.run()
