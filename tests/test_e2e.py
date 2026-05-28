"""Test end-to-end sin micrófono: TTS → STT → LLM → acción.

Sintetiza varias frases con Piper, las pasa por Whisper para transcribirlas,
las envía al LLM y verifica que cada una desencadena (o no) la tool esperada.

Ejecutar:
    cd '/home/javin/Documentos/26004 IA local'
    .venv/bin/python -m tests.test_e2e
"""
from __future__ import annotations

from app.actions import run_tool_call
from app.llm import ask
from app.stt import STT
from app.tts import TTS


CASES = [
    {
        "say": "Abre Firefox",
        "expect_tool": "abrir_aplicacion",
        "expect_args_subset": {"nombre": "firefox"},
        "run_action": False,
    },
    {
        "say": "Sube el volumen un veinte por ciento",
        "expect_tool": "subir_volumen",
        "expect_args_subset": {},
        "run_action": False,
    },
    {
        "say": "Silencia el audio",
        "expect_tool": "silenciar",
        "expect_args_subset": {},
        "run_action": False,
    },
    {
        "say": "Cuéntame un chiste corto, por favor",
        "expect_tool": None,
        "expect_args_subset": {},
        "run_action": False,
    },
]


def _check_tool(actual: list[dict], expected_name: str | None,
                expected_args_subset: dict) -> tuple[bool, str]:
    if expected_name is None:
        if not actual:
            return True, "ok (sin tool, como se esperaba)"
        return False, f"se esperaba sin tool, hubo {[t['name'] for t in actual]}"
    if not actual:
        return False, f"se esperaba tool {expected_name}, no hubo ninguna"
    names = [t["name"] for t in actual]
    if expected_name not in names:
        return False, f"se esperaba {expected_name}, hubo {names}"
    tool = next(t for t in actual if t["name"] == expected_name)
    for k, v in (expected_args_subset or {}).items():
        if str(tool["arguments"].get(k, "")).lower() != str(v).lower():
            return False, (
                f"tool {expected_name}: arg {k} esperado={v!r}, "
                f"recibido={tool['arguments'].get(k)!r}"
            )
    return True, f"ok ({expected_name}{tool['arguments']})"


def main() -> int:
    print("Cargando TTS, STT y LLM…", flush=True)
    tts = TTS()
    stt = STT()

    failures = 0
    for case in CASES:
        print(f"\n--- '{case['say']}'")
        audio = tts.synth(case["say"])
        print(f"  audio: {audio.shape[0] / 16000:.2f}s")

        transcription = stt.transcribe(audio)
        print(f"  STT: {transcription!r}")
        if not transcription:
            print("  ⚠️ Whisper no entendió nada")
            failures += 1
            continue

        reply, tools = ask(transcription)
        print(f"  LLM reply: {reply[:80]!r}")
        print(f"  LLM tools: {tools}")

        ok, msg = _check_tool(tools, case["expect_tool"], case["expect_args_subset"])
        marker = "✅" if ok else "❌"
        print(f"  {marker} {msg}")
        if not ok:
            failures += 1
            continue

        if case["run_action"] and tools:
            for t in tools:
                result = run_tool_call(t["name"], t["arguments"])
                print(f"  acción ejecutada → {result}")

    print(f"\n=== {len(CASES) - failures}/{len(CASES)} casos OK ===")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
