"""Exercise actual FFmpeg decoding of silent fixtures and mocked model responses."""
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import Mock
from src.llm.llm_client import LLMClient
from src.preprocessing.audio_processor import AudioProcessor
from src.speech.speech_transcriber import SpeechTranscriber
from tests.test_llm_client import reply

class SpeechTests(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wav = root/"audio_001.wav"
            with wave.open(str(wav),"wb") as f:
                f.setparams((1,2,16000,0,"NONE",""))
                f.writeframes(bytes(960000))
            send = Mock(return_value=reply(dict(track_id=wav.stem,detected_language="Arabic",
                                                 transcription="اختبار")))
            rows = SpeechTranscriber(LLMClient("mock",root,send)).run([wav],root)
            self.assertEqual(rows[0].duration_s,30)
            self.assertEqual((root/"transcripts/audio_001.txt").read_text(encoding="utf8"),"اختبار")
            self.assertIn("اختبار",(root/"transcripts.csv").read_text(encoding="utf-8-sig"))

    def test_silence_and_duration_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for seconds in (1,31):
                subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i","anullsrc",
                                "-t",str(seconds),str(root/f"video_{seconds}.mp4")],check=True)
            self.assertEqual(AudioProcessor().prepare(root,root/"out"),[])
