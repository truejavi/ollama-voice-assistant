"""Test rápido del LLM con function calling. Ejecutar con:

    cd '/home/javin/Documentos/26004 IA local'
    .venv/bin/python -m tests.test_llm
"""
from app.llm import ask


CASES = [
    "abre firefox",
    "sube el volumen un 20 por ciento",
    "silencia el audio",
    "cuéntame un chiste corto",
]


def main() -> None:
    for c in CASES:
        print(f"\n--- {c}")
        reply, tools = ask(c)
        print(f"reply: {reply!r}")
        print(f"tools: {tools}")


if __name__ == "__main__":
    main()
