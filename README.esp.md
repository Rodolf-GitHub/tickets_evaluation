# LLM-Based Ticket Reply Evaluation

Herramienta en Python que evalúa respuestas generadas por IA a tickets de soporte. Toma `data/tickets.csv` (columnas `ticket`, `reply`) y genera `data/tickets_evaluated.csv` con cuatro columnas adicionales: `content_score`, `content_explanation`, `format_score`, `format_explanation`.

## Archivos clave
- `evaluate_tickets.py` — script principal.
- `data/tickets.csv` — ejemplo de entrada.
- `data/tickets_evaluated.csv` — salida.
- `tests/test_evaluate_tickets.py` — pruebas (pytest).
- `scripts/run_eval.sh` — runner sencillo.

## Instalación (recomendado)
Se recomienda tener `uv` para gestionar el entorno y ejecutar comandos del proyecto.

1) Instalar `uv`:
```bash
pip install uv
```

2) Preparar el entorno del proyecto con `uv`:
```bash
# sincroniza el entorno del proyecto con las dependencias declaradas
uv sync
```

Si no se usa `uv`, crear y activar un virtualenv e instalar las dependencias manualmente:
```bash
python -m venv .venv
# Windows (Git Bash)
source .venv/Scripts/activate
pip install openai python-dotenv pytest
```

## Variables de entorno
Configurar la clave de la API antes de ejecutar:
```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o"  # opcional
```

## Uso
Con `uv` (recomendado):
```bash
uv run python evaluate_tickets.py --input data/tickets.csv --output data/tickets_evaluated.csv
```

Sin `uv`:
```bash
python evaluate_tickets.py --input data/tickets.csv --output data/tickets_evaluated.csv
```

Usando el runner:
```bash
chmod +x scripts/run_eval.sh || true
./scripts/run_eval.sh
```

## Tests
Ejecutar pruebas:
```bash
uv run pytest -q
# o
pytest -q
```

## Comportamiento de errores
El script escribe el CSV final solo si todas las filas se procesan con éxito. Si ocurre un error en la llamada al LLM se imprime en consola y no se genera el archivo final.

Actualizado el : 23 de Octubre de 2025