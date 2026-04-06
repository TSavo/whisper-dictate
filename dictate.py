"""
Push-to-talk dictation client for Windows.
Hold Ctrl+Shift to record, release to transcribe and type.
Supports overlapping — start a new recording while the previous
one is still being transcribed. Results are typed in order.
"""

import keyboard

from config import (
    SERVER_URL, MODEL_NAME, HOTKEY, SAMPLE_RATE, CHANNELS,
    INPUT_DEVICE, MAX_RETRIES, TRANSCRIBE_TIMEOUT, MAX_TRANSCRIPTION_WORKERS,
)
from audio import AudioRecorder
from transcriber import Transcriber
from typer import Typer
from pipeline import DictationPipeline
from hotkey import HotkeyListener


def main():
    print("=" * 50)
    print("  Whisper Dictation Client")
    print(f"  Server:  {SERVER_URL}")
    print(f"  Hotkey:  {HOTKEY} (hold to record)")
    print("  Press Ctrl+C to quit")
    print("=" * 50)

    transcriber = Transcriber(SERVER_URL, MODEL_NAME, MAX_RETRIES, TRANSCRIBE_TIMEOUT)
    info = transcriber.health_check()
    if info:
        print(f"  Server OK: {info}")

    recorder = AudioRecorder(SAMPLE_RATE, CHANNELS, INPUT_DEVICE)
    recorder.find_device()
    recorder.start_stream()

    typer = Typer()
    pipeline = DictationPipeline(transcriber, typer, MAX_TRANSCRIPTION_WORKERS)
    pipeline.start()

    def on_press():
        recorder.begin_recording()
        print("  Recording...")

    def on_release():
        chunks = recorder.end_recording()
        if chunks:
            wav = AudioRecorder.make_wav(chunks, SAMPLE_RATE, CHANNELS)
            pipeline.submit(wav)

    listener = HotkeyListener(on_press, on_release)
    listener.start()

    print(f"\n  Ready! Hold {HOTKEY} and speak.\n")

    try:
        keyboard.wait()
    except KeyboardInterrupt:
        print("\n  Bye!")
    finally:
        listener.stop()
        recorder.stop_stream()
        pipeline.shutdown()


if __name__ == "__main__":
    main()
