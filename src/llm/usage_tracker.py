"""Per-attempt usage accounting. Empty costs mean unknown."""
import csv
import os
from datetime import datetime, timezone
from pathlib import Path

class UsageTracker:
    """Estimate token charges when all applicable rates are configured."""
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, model: str, kind: str, request: str, response: dict,
               elapsed: float, status: str, hit: bool) -> None:
        usage = response.get("usageMetadata", {})
        n = usage.get("promptTokenCount")
        out = usage.get("candidatesTokenCount")
        thought = usage.get("thoughtsTokenCount", 0)
        cost = 0 if hit else ""
        if not hit and n is not None and out is not None:
            try:
                audio = 0
                if kind == "speech":
                    audio = next(x["tokenCount"] for x in usage["promptTokensDetails"]
                                 if x["modality"] == "AUDIO")
                rate = lambda key: float(os.environ[key + "_USD_PER_MILLION"])
                cost = ((n-audio)*rate("INPUT") + (out+thought)*rate("OUTPUT")
                        + (audio*rate("AUDIO") if audio else 0))/1e6
            except (KeyError, ValueError, StopIteration, TypeError):
                pass
        row = dict(utc=datetime.now(timezone.utc).isoformat(), model=model,
                   version=response.get("modelVersion",""), modality=kind, request_id=request,
                   provider_id=response.get("responseId",""), input_tokens=n, output_tokens=out,
                   thinking_tokens=thought if usage else "", estimated_usd=cost,
                   elapsed_s=round(elapsed,4), cache_hit=hit, status=status)
        with self.path.open("a", newline="", encoding="utf8") as f:
            writer = csv.DictWriter(f, fieldnames=row)
            if f.tell() == 0:
                writer.writeheader()
            writer.writerow(row)
