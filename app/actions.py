"""Catálogo de acciones que el LLM puede invocar mediante function calling.

Cada acción se define con el decorador @action, que registra:
- la función Python que ejecutará la acción
- el JSON schema que se le pasa al LLM como "tool"

Para añadir nuevas acciones: copiar el patrón de cualquiera de las funciones
de abajo. El decorador hace todo el trabajo.
"""
from __future__ import annotations

import shutil
import subprocess
from typing import Callable

ACTIONS: dict[str, dict] = {}


def action(name: str, description: str, parameters: dict) -> Callable:
    def wrap(fn: Callable) -> Callable:
        ACTIONS[name] = {
            "fn": fn,
            "schema": {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": parameters,
                },
            },
        }
        return fn
    return wrap


@action(
    "abrir_aplicacion",
    "Abre una aplicación del sistema por su nombre de ejecutable "
    "(por ejemplo: firefox, code, gnome-calculator).",
    {
        "type": "object",
        "properties": {
            "nombre": {
                "type": "string",
                "description": "Nombre del ejecutable a lanzar.",
            }
        },
        "required": ["nombre"],
    },
)
def abrir_aplicacion(nombre: str) -> str:
    if shutil.which(nombre) is None:
        return f"No encuentro la aplicación '{nombre}' en el PATH."
    subprocess.Popen([nombre], start_new_session=True)
    return f"Abriendo {nombre}."


@action(
    "subir_volumen",
    "Sube el volumen del sistema en un porcentaje dado (1-100).",
    {
        "type": "object",
        "properties": {
            "porcentaje": {
                "type": "integer",
                "description": "Cuánto subir, de 1 a 100. Si no se indica, 10.",
                "minimum": 1,
                "maximum": 100,
            }
        },
    },
)
def subir_volumen(porcentaje: int = 10) -> str:
    subprocess.run(
        ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"+{porcentaje}%"],
        check=False,
    )
    return f"Volumen +{porcentaje}%."


@action(
    "bajar_volumen",
    "Baja el volumen del sistema en un porcentaje dado (1-100).",
    {
        "type": "object",
        "properties": {
            "porcentaje": {
                "type": "integer",
                "description": "Cuánto bajar, de 1 a 100. Si no se indica, 10.",
                "minimum": 1,
                "maximum": 100,
            }
        },
    },
)
def bajar_volumen(porcentaje: int = 10) -> str:
    subprocess.run(
        ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"-{porcentaje}%"],
        check=False,
    )
    return f"Volumen -{porcentaje}%."


@action(
    "silenciar",
    "Activa o desactiva el silenciado del audio del sistema.",
    {"type": "object", "properties": {}},
)
def silenciar() -> str:
    subprocess.run(
        ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"],
        check=False,
    )
    return "Silencio conmutado."


TOOLS_SCHEMA = [a["schema"] for a in ACTIONS.values()]


def run_tool_call(name: str, arguments: dict) -> str:
    if name not in ACTIONS:
        return f"Acción desconocida: {name}"
    try:
        return ACTIONS[name]["fn"](**(arguments or {}))
    except TypeError as e:
        return f"Argumentos inválidos para {name}: {e}"
    except Exception as e:
        return f"Error ejecutando {name}: {e}"
