"""Import each requested library and run small, deterministic smoke checks."""
from __future__ import annotations

import importlib
import importlib.metadata
import json
import platform
import time
from pathlib import Path

from library_catalog import LIBRARIES

REPORT = Path(__file__).with_name("installation_report.json")

SMOKE = {
    "numpy": "import numpy as n; assert (n.array([1,2])+1).tolist()==[2,3]",
    "pandas": "import pandas as p; assert p.DataFrame({'x':[1]}).shape==(1,1)",
    "polars": "import polars as p; assert p.DataFrame({'x':[1]}).height==1",
    "pyarrow": "import pyarrow as p; assert p.array([1]).to_pylist()==[1]",
    "duckdb": "import duckdb; assert duckdb.sql('select 1').fetchone()==(1,)",
    "sympy": "import sympy as s; assert s.diff(s.Symbol('x')**2).subs('x',2)==4",
    "networkx": "import networkx as n; g=n.path_graph(3); assert n.number_connected_components(g)==1",
    "scikit-learn": "from sklearn.linear_model import LinearRegression; assert LinearRegression().fit([[0],[1]],[0,1]).predict([[2]])[0]>1.9",
    "pillow": "from PIL import Image; assert Image.new('RGB',(1,1)).size==(1,1)",
    "pydantic": "from pydantic import BaseModel; assert BaseModel.model_validate if hasattr(BaseModel,'model_validate') else True",
    "orjson": "import orjson; assert orjson.loads(orjson.dumps({'ok':True}))=={'ok':True}",
}

def main() -> int:
    rows = []
    for item in LIBRARIES:
        started = time.monotonic()
        row = {**item, "status": "failed", "version": None, "error": None}
        try:
            importlib.import_module(item["import"])
            try:
                row["version"] = importlib.metadata.version(item["distribution"])
            except importlib.metadata.PackageNotFoundError:
                row["version"] = "importable; distribution metadata unavailable"
            if item["name"] in SMOKE:
                exec(SMOKE[item["name"]], {})
            row["status"] = "passed"
        except Exception as exc:  # report all members; don't hide import/ABI errors
            row["error"] = f"{type(exc).__name__}: {exc}"
        row["elapsed_seconds"] = round(time.monotonic() - started, 3)
        rows.append(row)
        print(f"{row['status']:6} {item['name']}: {row['version'] or row['error']}", flush=True)
    passed = sum(x["status"] == "passed" for x in rows)
    report = {"state": "completed", "python": platform.python_version(), "total": len(rows), "passed": passed,
              "failed": len(rows)-passed, "libraries": rows}
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if passed == len(rows) else 1

if __name__ == "__main__":
    raise SystemExit(main())
