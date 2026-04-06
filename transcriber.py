"""HTTP client for the ASR transcription server."""

import re
import time
import requests


class Transcriber:
    """Sends WAV audio to an OpenAI-compatible ASR endpoint and parses the response.

    Supports Qwen3-ASR via vLLM, which wraps transcriptions in <asr_text> tokens.
    Includes retry logic with linear backoff.
    """
    def __init__(self, server_url, model_name, max_retries=3, timeout=30):
        self._server_url = server_url
        self._model_name = model_name
        self._max_retries = max_retries
        self._timeout = timeout

    def transcribe(self, wav_buf):
        """Send a WAV buffer to the server and return the transcribed text, or None on failure."""
        for attempt in range(self._max_retries):
            try:
                wav_buf.seek(0)
                resp = requests.post(
                    self._server_url,
                    files={"file": ("audio.wav", wav_buf, "audio/wav")},
                    data={"model": self._model_name, "response_format": "json"},
                    timeout=self._timeout,
                )
                resp.raise_for_status()
                raw = resp.json().get("text", "")
                return self.parse_asr_text(raw)
            except Exception as e:
                if attempt < self._max_retries - 1:
                    print(f"  [retry {attempt+1}/{self._max_retries}] {e}")
                    time.sleep(1 * (attempt + 1))
                else:
                    print(f"  [error] {e}")
        return None

    @staticmethod
    def parse_asr_text(raw):
        """Extract clean text from ASR output that may contain <asr_text> markup."""
        m = re.search(r"<asr_text>(.*?)(?:</asr_text>|$)", raw, re.DOTALL)
        if m:
            return m.group(1).strip()
        cleaned = re.sub(r"<[^>]+>", "", raw)
        cleaned = re.sub(r"language\s+\w+", "", cleaned)
        return cleaned.strip()

    def health_check(self):
        """Check if the ASR server is reachable. Returns info dict or None."""
        try:
            base = self._server_url.split("/v1/")[0]
            r = requests.get(f"{base}/health", timeout=5)
            r.raise_for_status()
            return r.json() if r.text else {"status": "ok"}
        except Exception as e:
            print(f"  WARNING: Server not reachable: {e}")
            return None
