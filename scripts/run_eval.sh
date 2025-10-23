#!/usr/bin/env bash
# Convenience runner: runs evaluation using the sample data directory
# Usage: ./scripts/run_eval.sh [--dry-run]

set -euo pipefail

# Allow optional dry-run flag in future; currently just runs with default paths
python evaluate_tickets.py --input data/tickets.csv --output data/tickets_evaluated.csv

echo "Wrote data/tickets_evaluated.csv"
