# Asistente de voz local

Asistente push-to-talk 100 % offline. STT con Whisper, LLM con Ollama y
function calling para ejecutar acciones del sistema.

## Uso

```bash
source .venv/bin/activate
python -m app.main
```

Mantén pulsada la **barra espaciadora** mientras hablas. Suelta para procesar.
Sal con `Ctrl+C`.

## Añadir nuevas acciones

Edita [app/actions.py](app/actions.py) y añade una función decorada con
`@action(nombre, descripción, parameters_schema)`. El decorador la registra
automáticamente como herramienta disponible para el LLM.

## Configuración

- Modelo LLM: `qwen2.5:7b-instruct` (cambiable en [app/llm.py](app/llm.py)).
- Modelo Whisper: `medium` int8 en CPU (cambiable en [app/stt.py](app/stt.py)).
- Tecla push-to-talk: `space` (cambiable en [app/audio.py](app/audio.py)).
- Modelos Ollama almacenados en `/run/media/javin/Nuevo vol/ollama_models`
  (configurado vía systemd drop-in).
