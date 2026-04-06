"""Configuration constants for the dictation client."""

SERVER_URL = "http://localhost:8789/v1/audio/transcriptions"
MODEL_NAME = "Qwen/Qwen3-ASR-1.7B"
HOTKEY = "ctrl+shift"
SAMPLE_RATE = 16000
CHANNELS = 1
INPUT_DEVICE = None
MAX_RETRIES = 3
TRANSCRIBE_TIMEOUT = 30
MAX_TRANSCRIPTION_WORKERS = 3
