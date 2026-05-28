"""Cliente del LLM local (Ollama) con esquema de tools (function calling)."""
from __future__ import annotations

import ollama

from .actions import TOOLS_SCHEMA

MODEL = "qwen2.5:7b-instruct"

SYSTEM_PROMPT = (
    "Eres un asistente de voz en español. Eres conciso y directo. "
    "Cuando el usuario pida realizar una acción del sistema, llama a la "
    "herramienta apropiada con los parámetros correctos. "
    "Si el usuario solo charla o hace una pregunta general, responde en "
    "texto breve, sin llamar a herramientas. "
    "Nunca inventes herramientas que no existen en la lista."
)


def ask(user_text: str) -> tuple[str, list[dict]]:
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ],
        tools=TOOLS_SCHEMA,
        options={"temperature": 0.2},
    )
    msg = response["message"]
    content = msg.get("content", "") or ""
    tool_calls = msg.get("tool_calls") or []
    normalized = []
    for tc in tool_calls:
        fn = tc.get("function", {})
        normalized.append({
            "name": fn.get("name"),
            "arguments": fn.get("arguments") or {},
        })
    return content, normalized
