# Universal Analysis Engine

A small FastAPI service that inventories analysis libraries and reports availability. It intentionally has no endpoint for arbitrary Python execution.

## Install

Target: Python 3.11 on Linux x86_64/CPU. Install the groups in order:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-all.txt
python verify_all.py
```

`requirements-core.txt` contains the service and core analysis stack. Optional, AI and media dependencies are split into separate files. The full set is large and may exceed free-build disk/time limits. graph-tool is a compiled system library and is not reliably available as a general pip package; see `compatibility_report.json`. A name in a requirements file is not proof of a successful import.

## Run

```bash
uvicorn app:app --host 0.0.0.0 --port 7860
```

Endpoints: `/health`, `/libraries`, `/libraries/status`, `/system/info`; Swagger UI: `/docs`.

## Docker

```bash
docker build -t universal-analysis-engine .
docker run --rm -p 7860:7860 universal-analysis-engine
```

The complete image may exceed free build/storage limits; no successful image build is claimed until the command is actually run. Git preserves source and configuration, while the container filesystem is ephemeral.

## Hosting and rebuild

Create a Docker Space on Hugging Face or a Render Web Service connected to the Git repository. Public deployment requires access to the account and authorization. Free Spaces can sleep and use ephemeral disk; Render free web services sleep after 15 minutes idle and lose local disk changes on restart/redeploy. Keep important files in Git. This repository does not claim an active deployment or 24/7 uptime.

Clone the repository and repeat the install steps or build the Docker image. `verify_all.py` writes per-library import and smoke-check results to `installation_report.json`.
