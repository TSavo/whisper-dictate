import io
import sys
import wave
import threading
import numpy as np
import sounddevice as sd


class AudioRecorder:
    def __init__(self, sample_rate, channels, device=None):
        self._sample_rate = sample_rate
        self._channels = channels
        self._device = device
        self._stream = None
        self._recording = False
        self._chunks = []
        self._lock = threading.Lock()

    @property
    def recording(self):
        return self._recording

    def find_device(self):
        if self._device is not None:
            return self._device
        for i, d in enumerate(sd.query_devices()):
            if d["max_input_channels"] > 0:
                self._device = i
                return i
        return None

    def start_stream(self):
        if self._device is None:
            self.find_device()
        if self._device is None:
            print("  ERROR: No input device found!")
            print(sd.query_devices())
            sys.exit(1)
        info = sd.query_devices(self._device)
        print(f"  Mic: [{self._device}] {info['name']}")
        self._stream = sd.InputStream(
            device=self._device,
            samplerate=self._sample_rate,
            channels=self._channels,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()

    def stop_stream(self):
        if self._stream:
            self._stream.stop()
            self._stream.close()

    def begin_recording(self):
        with self._lock:
            self._chunks = []
            self._recording = True

    def end_recording(self):
        with self._lock:
            self._recording = False
            chunks = self._chunks[:]
            self._chunks = []
        return chunks if chunks else None

    def _callback(self, indata, frames, time_info, status):
        if self._recording:
            with self._lock:
                self._chunks.append(indata.copy())

    @staticmethod
    def make_wav(chunks, sample_rate, channels):
        audio = np.concatenate(chunks)
        audio_int16 = (audio * 32767).astype(np.int16)
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(audio_int16.tobytes())
        buf.seek(0)
        return buf
