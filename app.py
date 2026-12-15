"""Read-only inventory and readiness API for the Universal Analysis Engine."""
from __future__ import annotations

import importlib.metadata
import importlib.util
import os
import platform
import sys
from typing import Any

from fastapi import FastAPI

from library_catalog import LIBRARIES

app = FastAPI(
    title="Universal Analysis Engine",
    description="Inventory and import readiness for analysis libraries. No code execution endpoint is provided.",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "Universal Analysis Engine"}


@app.get("/libraries")
def libraries() -> dict[str, Any]:
    return {"count": len(LIBRARIES), "libraries": LIBRARIES}


@app.get("/libraries/status")
def library_status() -> dict[str, Any]:
    results = []
    for item in LIBRARIES:
        try:
            available = importlib.util.find_spec(item["import"]) is not None
        except (ImportError, ModuleNotFoundError, ValueError):
            available = False
        try:
            version = importlib.metadata.version(item["distribution"])
        except importlib.metadata.PackageNotFoundError:
            version = None
        # The bundled installation report describes a different environment
        # (usually the developer's machine), so it cannot establish readiness
        # on this host. find_spec only checks presence; it does not import-test.
        import_status = "present_unverified" if available else "not_installed"
        results.append({**item, "installed": available, "version": version,
                        "import_status": import_status, "ready": False})
    return {"count": len(results), "installed_count": sum(x["installed"] for x in results),
            "import_verified_count": 0,
            "ready_count": sum(x["ready"] for x in results), "libraries": results}


@app.get("/system/info")
def system_info() -> dict[str, Any]:
    return {
        "python": sys.version,
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "cpu_count": os.cpu_count(),
        "memory_limit_bytes": _memory_limit(),
        "device_policy": "CPU only; no model execution endpoint",
    }


def _memory_limit() -> int | None:
    try:
        with open("/sys/fs/cgroup/memory.max", encoding="ascii") as f:
            value = f.read().strip()
        return int(value) if value.isdigit() else None
    except OSError:
        return None
