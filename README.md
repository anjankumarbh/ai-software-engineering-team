# AI Studio — AI Software Engineering Team

A full-stack Agentic AI application that transforms
natural-language software requirements into reviewed,
tested and human-approved software source code.

## Features

- Seven specialized AI agents
- Multi-agent orchestration using LangGraph
- Automatic development retries
- Human-in-the-Loop approval and clarification
- Persistent workflow checkpoints
- Session management and controlled recovery
- Project version history
- Long-term agent memory
- Retrieval-Augmented Generation (RAG)
- Model Context Protocol (MCP) integration
- Input and output guardrails
- Docker-based isolated code testing
- Evaluation metrics and execution logging
- FastAPI REST backend
- React and TypeScript frontend
- Generated code viewing and downloading
- API key authentication
- Local production deployment using Nginx and Docker Compose

## Technology Stack

### Agentic AI
Python, OpenAI, LangChain, LangGraph, MCP

### Backend
FastAPI, Uvicorn, Pydantic

### Frontend
React, TypeScript, Vite, Tailwind CSS

### Storage
SQLite, ChromaDB, JSON-based storage

### Deployment
Docker, Docker Compose, Nginx

### Observability
Python logging, LangSmith, workflow evaluation metrics

## Architecture

User
  -> React Frontend
  -> FastAPI Backend
  -> LangGraph Workflow
  -> AI Agents
  -> Docker Sandbox
  -> Human Approval
  -> Software Delivery

## Local Setup

Prerequisites:

- Python 3.12
- Docker Engine or Docker Desktop
- Docker Compose
- Bash

Create a Python virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Review and install the recorded dependencies:

```bash
python -m pip install -r requirements.local.txt
```

The dependency file is a local environment snapshot.
Compatibility with other operating systems must be verified.

Create the environment configuration:

```bash
cp .env.example .env
```

Configure the required API keys in `.env`.

## Run the Application

Start Docker Desktop, then execute:

```bash
./scripts/start.sh
```

Open:

http://127.0.0.1:8080

Enter the configured backend API key.

## Stop the Application

Stop the backend with Ctrl+C when no workflow is running.

Then execute:

```bash
./scripts/stop.sh
```

## Current Limitations

Version 1 is intended for local, single-user demonstrations.

- Shared generated workspace
- Shared agent memory
- One unfinished workflow at a time
- Basic API key authentication
- Limited workflow recovery
- Synchronous workflow execution
- No real-time agent progress streaming
- Generated software requires independent review
- Not suitable for unrestricted public access

## Future Improvements

- Individual user authentication and authorization
- Isolated project workspaces and memory
- Background execution and parallel workflows
- Real-time agent progress
- Stronger sandbox isolation
- Cloud deployment
- Automated CI/CD
- Advanced evaluation and monitoring

## Version 1.0.0 — Stable Release

### Deployment and Verification

- Local production deployment using Docker Compose and Nginx.
- Private HTTPS remote access using Tailscale Serve.
- Restricted network access policies.
- Remote connectivity verified using Android mobile data.
- Persistent asynchronous runtime for agent execution.
- Workflow recovery verified after an actual execution failure.
- Automated frontend state refresh after workflow errors.
- GitHub Actions CI with Python syntax verification, frontend linting and production build checks.
- Startup and shutdown automation.

### Known Limitations

- Desktop-first UI with limited mobile responsiveness.
- Shared project workspace, history and agent memory.
- Basic API key authentication without individual user accounts.
- One unfinished workflow at a time.
- Limited workflow recovery capabilities.
- No real-time agent progress streaming.
- Host machine must remain active for remote access.
- Independent external-user access restrictions require further testing.

### Release Status

Version 1.0.0 is a functional portfolio and demonstration release.

It is intended for local use and controlled private demonstrations, not unrestricted public or commercial deployment.