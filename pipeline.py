"""Queued dictation pipeline with parallel transcription and ordered output.

Transcription jobs run concurrently in a thread pool, but results are
typed in submission order. A dedicated output worker drains completed
futures from the front of an ordered deque.
"""

import threading
from collections import deque
from concurrent.futures import ThreadPoolExecutor


class DictationPipeline:
    """Manages the transcribe → type pipeline with concurrent transcription.

    Jobs are submitted via submit(wav_buf) and transcribed in parallel.
    A single output worker thread types results in FIFO order, blocking
    on the head-of-line future until it completes.
    """
    def __init__(self, transcriber, typer, max_workers=3):
        self._transcriber = transcriber
        self._typer = typer
        self._pool = ThreadPoolExecutor(max_workers=max_workers)
        self._pending = deque()
        self._lock = threading.Lock()
        self._job_counter = 0
        self._event = threading.Event()
        self._running = True
        self._thread = threading.Thread(target=self._output_worker, daemon=True)

    def start(self):
        """Start the output worker thread."""
        self._thread.start()

    def submit(self, wav_buf):
        """Submit a WAV buffer for transcription. Returns immediately."""
        with self._lock:
            self._job_counter += 1
            job_id = self._job_counter
        future = self._pool.submit(self._transcribe_job, job_id, wav_buf)
        future.add_done_callback(lambda _: self._event.set())
        with self._lock:
            self._pending.append((job_id, future))
            pending = len(self._pending)
        self._event.set()
        if pending > 1:
            print(f"  Queued (#{job_id}, {pending - 1} ahead)")

    def _transcribe_job(self, job_id, wav_buf):
        print(f"  [{job_id}] Transcribing...")
        text = self._transcriber.transcribe(wav_buf)
        return (job_id, text)

    def _output_worker(self):
        while self._running:
            self._event.wait(timeout=1.0)
            self._event.clear()
            self._drain_ready()

    def _drain_ready(self):
        while True:
            with self._lock:
                if not self._pending:
                    return
                job_id, future = self._pending[0]
                if not future.done():
                    return
                self._pending.popleft()
            job_id, text = future.result()
            if text:
                print(f'  [{job_id}] >> "{text}"')
                self._typer.type_text(text)
            else:
                print(f"  [{job_id}] (no transcription)")

    def shutdown(self):
        self._running = False
        self._event.set()
        self._pool.shutdown(wait=False)
