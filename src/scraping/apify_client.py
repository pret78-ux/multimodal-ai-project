import os
from apify_client import ApifyClient
from dotenv import load_dotenv
load_dotenv()
class ApifyScraper:
    def __init__(self):
        token = os.getenv("APIFY_TOKEN")
        self.client = ApifyClient(token)
    def run_actor(self, actor_id: str, run_input: dict) -> list:
        run = self.client.actor(actor_id).call(run_input=run_input)
        dataset_id = run["defaultDatasetId"] if isinstance(run, dict) else run.default_dataset_id
        items = list(self.client.dataset(dataset_id).iterate_items())
        return items
