# whisper-dictate

Push-to-talk dictation for Windows. Hold **Ctrl+Shift** to record, release to transcribe and type. Audio is sent to a self-hosted [Qwen3-ASR](https://github.com/QwenLM/Qwen3-ASR) server running on a GPU via [vLLM](https://github.com/vllm-project/vllm).

## Features

- **Push-to-talk** — hold Ctrl+Shift to record, release to transcribe
- **Queued pipeline** — start a new recording while the previous one is still transcribing; results are typed in order
- **Parallel transcription** — up to 3 concurrent transcriptions via thread pool
- **Ghost TTY compatible** — uses Caps Lock toggle instead of Shift for capital letters
- **Auto-reconnect** — `start.bat` uses `autossh` for resilient SSH tunneling to the GPU server

## Architecture

```
HotkeyListener → AudioRecorder → DictationPipeline → Typer
                                       ↓
                                  ThreadPool (3)
                                       ↓
                                Transcriber (HTTP)
                                       ↓
                                 Ordered output
```

| File | Responsibility |
|---|---|
| `dictate.py` | Entry point — wires components |
| `config.py` | All configuration constants |
| `audio.py` | Microphone capture via sounddevice |
| `transcriber.py` | HTTP client for ASR server |
| `typer.py` | Types text via pynput with Caps Lock workaround |
| `pipeline.py` | Queued pipeline with ordered output |
| `hotkey.py` | Ctrl+Shift hotkey detection |

## Requirements

- Windows 10/11
- Python 3.11+
- A GPU server running Qwen3-ASR via vLLM

### Python dependencies

```
pip install sounddevice numpy requests keyboard pynput
```

### Server setup

The transcription server runs Qwen3-ASR-1.7B via `qwen-asr-serve` (a vLLM wrapper) in Docker:

```bash
# On your GPU server
git clone https://github.com/TSavo/whisper-dictate.git
# See server/ directory for Docker setup, or run directly:
pip install "qwen-asr[vllm]"
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --gpu-memory-utilization 0.85 --max-model-len 4096 --host 0.0.0.0 --port 8789
```

## Usage

### Quick start

```bash
# Edit config.py to set your server URL, then:
python dictate.py
```

### With SSH tunnel (remote GPU server)

```bash
# start.bat sets up an autossh tunnel and launches the client
start.bat
```

### Configuration

Edit `config.py`:

```python
SERVER_URL = "http://localhost:8789/v1/audio/transcriptions"
MODEL_NAME = "Qwen/Qwen3-ASR-1.7B"
HOTKEY = "ctrl+shift"
SAMPLE_RATE = 16000
INPUT_DEVICE = None  # Set to device index or None for auto-detect
MAX_TRANSCRIPTION_WORKERS = 3
```

## License

MIT
