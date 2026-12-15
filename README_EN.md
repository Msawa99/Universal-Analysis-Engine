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

## Free deployment

`render.yaml` configures Render's free Python Web Service with Uvicorn and FastAPI, without Docker. Connect the GitHub repository to Render and create a Blueprint. Render free web services spin down after 15 minutes idle and have ephemeral filesystems; Git preserves the code. The current Hugging Face Space is a static file mirror and does not run FastAPI.

Clone the repository and repeat the install steps or connect it to Render using `render.yaml`. `verify_all.py` writes per-library import and smoke-check results to `installation_report.json`.
