#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$PROJECT_ROOT"

echo "Stopping frontend container..."

docker compose down

echo ""
echo "Frontend stopped."
echo "Stop the FastAPI terminal using Ctrl+C if still running."
echo "Existing project data has not been deleted."