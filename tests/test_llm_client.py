"""No paid calls. Mock only the Gemini transport."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
import httpx
from src.llm.llm_client import LLMClient

def reply(value):
    return {"candidates":[{"content":{"parts":[{"text":json.dumps(value)}]}}]}

class ClientTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.send = Mock()
        self.client = LLMClient("test", self.path, self.send)
        self.comments = [{"comment_id":"1","text":"test"}]
        self.good = [dict(comment_id="1", sentiment="neutral",sentiment_score=.8,entities=[])]

    @patch("time.sleep")
    def test_retry_invalid_network_and_cache(self,sleep):
        self.send.side_effect = [httpx.ReadTimeout("test"),reply([]),reply(self.good)]
        for _ in range(2):
            self.assertEqual(self.client.analyze_text(self.comments),self.good)
        self.assertEqual(self.send.call_count,3)
        self.assertIn("invalid",self.client.tracker.path.read_text())

    @patch("time.sleep")
    def test_bad_id_not_cached(self,sleep):
        self.good[0]["comment_id"]="2"
        self.send.return_value = reply(self.good)
        with self.assertRaises(RuntimeError):
            self.client.analyze_text(self.comments)
        self.assertEqual(self.send.call_count,4)
        self.assertFalse(list(self.path.rglob("*.json")))

    def test_image(self):
        image = self.path/"test.jpg"
        image.write_bytes(b"placeholder")
        items = [dict(label=str(x),bbox=[x,0,x+10,10],color="red",size="small",
                      position="left",confidence=.9) for x in (1,20,40)]
        self.send.return_value = reply(dict(image_id="test",objects=items))
        self.assertEqual(self.client.analyze_image(image)["objects"],items)

    def test_permanent_error(self):
        self.send.side_effect = httpx.HTTPStatusError("bad",request=httpx.Request("POST","https://example.com"),
                                                     response=httpx.Response(403))
        with self.assertRaises(httpx.HTTPStatusError):
            self.client.analyze_text(self.comments)
        self.assertEqual(self.send.call_count,1)

    def test_cost(self):
        import os
        import csv
        r = reply(self.good)
        r["usageMetadata"] = dict(promptTokenCount=100,candidatesTokenCount=50)
        self.send.return_value = r
        with patch.dict(os.environ,INPUT_USD_PER_MILLION="1",OUTPUT_USD_PER_MILLION="2"):
            self.client.analyze_text(self.comments)
        with self.client.tracker.path.open() as f:
            self.assertAlmostEqual(float(next(csv.DictReader(f))["estimated_usd"]),.0002)
