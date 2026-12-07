#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$PROJECT_ROOT"

echo "=========================================="
echo " AI Software Engineering Team - V1"
echo "=========================================="

if ! docker info > /dev/null 2>&1; then
    echo "Docker is not running."
    echo "Start Docker Desktop and try again."
    exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
    echo "Python virtual environment not found."
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "Backend environment file not found."
    exit 1
fi

if ! docker image inspect ai-team-sandbox:v1 > /dev/null 2>&1; then
    echo "Building Docker sandbox image..."

    docker build \
        -t ai-team-sandbox:v1 \
        - < Dockerfile.sandbox
fi

if lsof -nP -iTCP:8000 -sTCP:LISTEN > /dev/null 2>&1; then
    echo "Port 8000 is already occupied."
    echo "Stop the existing backend before continuing."
    exit 1
fi

echo "Starting production frontend..."

docker compose up -d --build frontend

echo ""
echo "Frontend: http://127.0.0.1:8080"
echo "Backend:  http://127.0.0.1:8000"
echo ""
echo "Starting FastAPI backend..."
echo "Press Ctrl+C to stop the backend."
echo ""

exec .venv/bin/python -m uvicorn \
    app.api:app \
    --host 127.0.0.1 \
    --port 8000