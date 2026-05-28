"""TTS local con Piper, usado para fabricar audio sintético en los tests.

No forma parte del flujo de producción del asistente. Permite cerrar el bucle
STT→LLM→acción sin micrófono real.
"""
from __future__ import annotations

import io
import wave
from pathlib import Path

import numpy as np
from piper import PiperVoice

VOICES_DIR = Path(__file__).resolve().parent.parent / "voices"
DEFAULT_VOICE = "es_ES-davefx-medium"


class TTS:
    def __init__(self, voice_name: str = DEFAULT_VOICE):
        model = VOICES_DIR / f"{voice_name}.onnx"
        if not model.exists():
            raise FileNotFoundError(
                f"No se encuentra la voz {voice_name} en {VOICES_DIR}. "
                f"Descárgala con: python -m piper.download_voices "
                f"{voice_name} --data-dir voices"
            )
        self.voice = PiperVoice.load(str(model))

    def synth(self, text: str, target_sr: int = 16_000) -> np.ndarray:
        """Sintetiza `text` y devuelve audio float32 mono a `target_sr` Hz."""
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            self.voice.synthesize_wav(text, wf)

        buf.seek(0)
        with wave.open(buf, "rb") as wf:
            sr = wf.getframerate()
            nframes = wf.getnframes()
            raw = wf.readframes(nframes)
            sampwidth = wf.getsampwidth()
            nchan = wf.getnchannels()

        if sampwidth != 2:
            raise RuntimeError(f"Piper devolvió sampwidth inesperado: {sampwidth}")
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if nchan > 1:
            audio = audio.reshape(-1, nchan).mean(axis=1)

        if sr != target_sr:
            audio = _resample_linear(audio, sr, target_sr)
        return audio


def _resample_linear(audio: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr:
        return audio
    duration = audio.shape[0] / src_sr
    n_out = int(round(duration * dst_sr))
    x_old = np.linspace(0, duration, num=audio.shape[0], endpoint=False)
    x_new = np.linspace(0, duration, num=n_out, endpoint=False)
    return np.interp(x_new, x_old, audio).astype(np.float32)
