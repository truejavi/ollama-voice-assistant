"""Wrapper de faster-whisper para transcripción en español.

Modelo "medium" en CPU con cuantización int8: libera la VRAM para el LLM
y mantiene buena precisión en español. Si la latencia molesta, bajar a "small".
"""
from __future__ import annotations

import numpy as np
from faster_whisper import WhisperModel


class STT:
    def __init__(
        self,
        model_size: str = "medium",
        device: str = "cpu",
        compute_type: str = "int8",
        cpu_threads: int = 6,
    ):
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
            cpu_threads=cpu_threads,
        )

    def transcribe(self, audio: np.ndarray) -> str:
        segments, _ = self.model.transcribe(
            audio,
            language="es",
            vad_filter=True,
            beam_size=1,
        )
        return " ".join(s.text.strip() for s in segments).strip()
