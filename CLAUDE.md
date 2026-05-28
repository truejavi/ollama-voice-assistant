# CLAUDE.md

Guía operativa para Claude Code en este repo. El README es para humanos; esto
es lo que necesitas tú para trabajar aquí sin romper nada.

## Qué es

Asistente de voz local, 100 % offline:
**push-to-talk (espacio) → Whisper (STT) → Qwen 2.5 7B (Ollama, function
calling) → ejecuta la acción Python correspondiente**.

## Comandos esenciales

Siempre desde `/home/javin/Documentos/26004 IA local`:

```bash
# Lanzar el asistente (necesita micro)
.venv/bin/python -m app.main

# Tests
.venv/bin/python -m tests.test_llm   # solo LLM con casos texto
.venv/bin/python -m tests.test_e2e   # TTS → STT → LLM (sin micro)

# Regenerar requirements tras tocar deps
.venv/bin/pip freeze > requirements.txt
```

No actives el venv: invoca los binarios por ruta para no depender del shell.

## Cómo añadir una acción nueva

Edita [app/actions.py](app/actions.py) y copia el patrón de cualquier acción
existente. El decorador `@action(name, description, parameters_schema)`
registra la función en `ACTIONS` y la exporta automáticamente en
`TOOLS_SCHEMA`. No hace falta tocar nada más.

Tras añadir una acción, añade un caso a `CASES` en
[tests/test_e2e.py](tests/test_e2e.py) y corre el test.

## Arquitectura mínima

- [app/main.py](app/main.py) — bucle PTT → STT → LLM → dispatch.
- [app/actions.py](app/actions.py) — catálogo de tools (decorador + ejecutor).
- [app/llm.py](app/llm.py) — cliente Ollama con `tools=TOOLS_SCHEMA`.
- [app/stt.py](app/stt.py) — wrapper de faster-whisper.
- [app/audio.py](app/audio.py) — captura push-to-talk (sounddevice + pynput).
- [app/tts.py](app/tts.py) — **solo para tests**, no se usa en producción.

## Gotchas (importante)

- **Modelos Ollama en disco externo**: `/run/media/javin/Nuevo vol/ollama_models`
  vía drop-in de systemd (`/etc/systemd/system/ollama.service.d/override.conf`).
  Si el disco no está montado, Ollama no arranca. Servicio corre como `javin`
  (NTFS solo deja escribir a uid=1000).
- **VRAM (GTX 1060 6 GB)**: LLM 7B ocupa la GPU. Whisper va en **CPU int8**
  para no competir. No subir Whisper a `device="cuda"` sin reducir antes el
  LLM.
- **Wayland**: `pynput` puede no capturar la tecla globalmente en algunas
  sesiones. Si falla, migrar a una mini-GUI tkinter con botón.
- **Python 3.14**: el venv usa la versión del sistema. Compilar `evdev`
  requiere `python3.14-dev` (ya instalado). Si recreas el venv en otra
  máquina, revisa que esté.
- **Acción `apagar_equipo` no existe**: cualquier acción destructiva debe
  pedirse explícitamente al usuario antes de añadirla.

## Modelos descargados

- LLM: `qwen2.5:7b-instruct` (4.7 GB) en el disco externo.
- STT: Whisper `medium` int8 en `~/.cache/huggingface/` (~1.5 GB).
- TTS (solo tests): `voices/es_ES-davefx-medium.onnx` (~63 MB).

## Lo que NO hay que hacer

- No mockear Ollama ni Whisper en los tests; usar `test_e2e.py` con TTS real.
- No añadir TTS al flujo de producción salvo que el usuario lo pida (decisión
  explícita: solo texto + acciones).
- No tocar el servicio systemd de Ollama sin pedir confirmación: requiere
  sudo y deja al usuario sin LLM si se rompe.
