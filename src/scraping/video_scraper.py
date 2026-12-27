"""Collect permitted public video files through Apify."""
import json
import os
from pathlib import Path
from urllib.parse import urlparse
import httpx
from config import ACTOR, reel_link

class VideoScraper:
    """Download actor results immediately, without logging signed links."""
    def collect(self, links: Path, folder: Path) -> None:
        from apify_client import ApifyClient
        urls = list(dict.fromkeys(reel_link(x) for x in links.read_text(encoding="utf-8-sig").splitlines()
                                  if x.strip()))
        if not urls:
            raise ValueError("Provide public Instagram https links, one per line")
        if not os.getenv("APIFY_TOKEN"):
            raise ValueError("Set APIFY_TOKEN")
        folder.mkdir(parents=True,exist_ok=True)
        offset = max((int(p.stem.split("_")[-1]) for p in folder.glob("video_*.mp4")),default=0)
        client = ApifyClient(os.environ["APIFY_TOKEN"])
        run = client.actor(ACTOR).call(run_input={"username":urls})
        if not run or run["status"] != "SUCCEEDED":
            raise RuntimeError("Check actor run in Apify")
        info = dict(actor=ACTOR,run_id=run["id"],dataset=run["defaultDatasetId"],
                    started=str(run.get("startedAt")),requested=len(urls),files=[])
        for i,row in enumerate(client.dataset(info["dataset"]).iterate_items(),1):
            url = row.get("videoUrl") or ""
            if not url.startswith("https://"):
                continue
            path = folder / f"video_{i+offset:03}.mp4"
            tmp = path.with_suffix(".part")
            try:
                with httpx.stream("GET",url,timeout=120,follow_redirects=True) as r:
                    r.raise_for_status()
                    with tmp.open("wb") as f:
                        for block in r.iter_bytes():
                            f.write(block)
                tmp.replace(path)
                info["files"].append(dict(file=path.name,dataset_row=i))
            except httpx.HTTPError:
                print("Download failed for row",i)
                tmp.unlink(missing_ok=True)
        (folder/f"manifest_{offset:03}.json").write_text(json.dumps(info,indent=2),encoding="utf8")
        if not info["files"]:
            raise RuntimeError("No downloads. Check actor output field videoUrl")
