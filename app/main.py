"""Bucle principal del asistente de voz local.

Flujo: pulsa ESPACIO → habla → suelta → Whisper transcribe → Qwen razona →
       si pide herramienta, se ejecuta; si no, se imprime su respuesta.

Salir con Ctrl+C.
"""
from __future__ import annotations

import sys

from .actions import run_tool_call
from .audio import PushToTalkRecorder
from .llm import ask
from .stt import STT


MIN_SAMPLES = 16_000 // 4  # menos de 0.25 s → probablemente ruido / falso click


def main() -> int:
    print("Cargando modelo de transcripción (Whisper)…", flush=True)
    stt = STT()

    print("Listo. Mantén pulsada la BARRA ESPACIADORA para hablar. Ctrl+C para salir.",
          flush=True)
    recorder = PushToTalkRecorder()
    recorder.start()

    try:
        while True:
            audio = recorder.record_one()
            if audio.size < MIN_SAMPLES:
                print("(audio demasiado corto, ignorado)", flush=True)
                continue

            print("Transcribiendo…", flush=True)
            text = stt.transcribe(audio)
            if not text:
                print("(no se entendió nada)", flush=True)
                continue
            print(f"Tú: {text}", flush=True)

            print("Pensando…", flush=True)
            reply, tool_calls = ask(text)

            if tool_calls:
                for tc in tool_calls:
                    name = tc["name"]
                    args = tc["arguments"]
                    print(f"→ Acción: {name}({args})", flush=True)
                    result = run_tool_call(name, args)
                    print(f"   Resultado: {result}", flush=True)
            if reply:
                print(f"Asistente: {reply}", flush=True)
            print("", flush=True)
    except KeyboardInterrupt:
        print("\nSaliendo…", flush=True)
        return 0
    finally:
        recorder.stop()


if __name__ == "__main__":
    sys.exit(main())
