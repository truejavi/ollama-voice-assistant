"""Captura de audio push-to-talk.

Mantén pulsada la tecla configurada (por defecto, espacio) para grabar.
Al soltarla, devuelve un np.ndarray float32 mono a 16 kHz listo para Whisper.
"""
from __future__ import annotations

import queue
import threading

import numpy as np
import sounddevice as sd
from pynput import keyboard

SAMPLE_RATE = 16_000
CHANNELS = 1
DTYPE = "float32"


class PushToTalkRecorder:
    def __init__(self, trigger_key: keyboard.Key = keyboard.Key.space):
        self.trigger_key = trigger_key
        self._pressed = threading.Event()
        self._released = threading.Event()
        self._listener: keyboard.Listener | None = None

    def _on_press(self, key):
        if key == self.trigger_key and not self._pressed.is_set():
            self._pressed.set()
            self._released.clear()

    def _on_release(self, key):
        if key == self.trigger_key and self._pressed.is_set():
            self._pressed.clear()
            self._released.set()

    def start(self) -> None:
        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
            suppress=False,
        )
        self._listener.start()

    def stop(self) -> None:
        if self._listener:
            self._listener.stop()
            self._listener = None

    def record_one(self) -> np.ndarray:
        """Bloquea hasta que el usuario pulse la tecla, graba, devuelve audio."""
        self._released.clear()
        self._pressed.wait()  # espera a que se pulse

        chunks: list[np.ndarray] = []
        q: queue.Queue = queue.Queue()

        def callback(indata, frames, time_info, status):
            if status:
                pass  # ignoramos overruns puntuales
            q.put(indata.copy())

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype=DTYPE,
            callback=callback,
            blocksize=int(SAMPLE_RATE * 0.05),  # 50 ms
        ):
            while self._pressed.is_set():
                try:
                    chunks.append(q.get(timeout=0.1))
                except queue.Empty:
                    continue

            while not q.empty():
                chunks.append(q.get_nowait())

        if not chunks:
            return np.zeros(0, dtype=np.float32)
        audio = np.concatenate(chunks, axis=0).reshape(-1)
        return audio.astype(np.float32)
