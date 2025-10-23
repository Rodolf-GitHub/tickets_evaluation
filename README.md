# LLM-Based Ticket Reply Evaluation

Python tool that evaluates AI-generated replies to support tickets. It takes `data/tickets.csv` (columns `ticket`, `reply`) and produces `data/tickets_evaluated.csv` with four additional columns: `content_score`, `content_explanation`, `format_score`, `format_explanation`.

## Key files
- `evaluate_tickets.py` — main script.
- `data/tickets.csv` — sample input.
- `data/tickets_evaluated.csv` — output.
- `tests/test_evaluate_tickets.py` — tests (pytest).
- `scripts/run_eval.sh` — simple runner.

## Installation (recommended)
It is recommended to have `uv` to manage the environment and run project commands.

1) Install `uv`:
```bash
pip install uv
```

2) Prepare the project environment with `uv`:
```bash
# sync the project environment with declared dependencies
uv sync
```

If not using `uv`, create and activate a virtualenv and install dependencies manually:
```bash
python -m venv .venv
# Windows (Git Bash)
source .venv/Scripts/activate
pip install openai python-dotenv pytest
```

## Environment variables
Set the API key before running:
```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o"  # optional
```

## Usage
With `uv` (recommended):
```bash
uv run python evaluate_tickets.py --input data/tickets.csv --output data/tickets_evaluated.csv
```

Without `uv`:
```bash
python evaluate_tickets.py --input data/tickets.csv --output data/tickets_evaluated.csv
```

Using the runner:
```bash
chmod +x scripts/run_eval.sh || true
./scripts/run_eval.sh
```

## Tests
Run tests:
```bash
uv run pytest -q
# or
pytest -q
```

## Error behavior
The script writes the final CSV only if all rows are processed successfully. If an error occurs during an LLM call, the error is printed to the console and the final file is not created.

Updated: October 23, 2025
```// filepath: c:\Users\Rodolfo\Desktop\tickets_evaluation\README.md
# LLM-Based Ticket Reply Evaluation

Python tool that evaluates AI-generated replies to support tickets. It takes `data/tickets.csv` (columns `ticket`, `reply`) and produces `data/tickets_evaluated.csv` with four additional columns: `content_score`, `content_explanation`, `format_score`, `format_explanation`.

## Key files
- `evaluate_tickets.py` — main script.
- `data/tickets.csv` — sample input.
- `data/tickets_evaluated.csv` — output.
- `tests/test_evaluate_tickets.py` — tests (pytest).
- `scripts/run_eval.sh` — simple runner.

## Installation (recommended)
It is recommended to have `uv` to manage the environment and run project commands.

1) Install `uv`:
```bash
pip install uv
```

2) Prepare the project environment with `uv`:
```bash
# sync the project environment with declared dependencies
uv sync
```

If not using `uv`, create and activate a virtualenv and install dependencies manually:
```bash
python -m venv .venv
# Windows (Git Bash)
source .venv/Scripts/activate
pip install openai python-dotenv pytest
```

## Environment variables
Set the API key before running:
```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o"  # optional
```

## Usage
With `uv` (recommended):
```bash
uv run python evaluate_tickets.py --input data/tickets.csv --output data/tickets_evaluated.csv
```

Without `uv`:
```bash
python evaluate_tickets.py --input data/tickets.csv --output data/tickets_evaluated.csv
```

Using the runner:
```bash
chmod +x scripts/run_eval.sh || true
./scripts/run_eval.sh
```

## Tests
Run tests:
```bash
uv run pytest -q
# or
pytest -q
```

## Error behavior
The script writes the final CSV only if all rows are processed successfully. If an error occurs during an LLM call, the error is printed to the console and the final file is not created.

Updated: October 23, 2025