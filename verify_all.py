"""Import each requested library and run small, deterministic smoke checks."""
from __future__ import annotations

import importlib.metadata
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

from library_catalog import LIBRARIES

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("USE_TF", "0")

REPORT = Path(__file__).with_name("installation_report.json")

SMOKE = {
    "numpy": "import numpy as n; assert (n.array([1,2])+1).tolist()==[2,3]",
    "scipy": "from scipy.optimize import minimize; assert minimize(lambda x:(x[0]-2)**2,[0.]).success",
    "statsmodels": "import statsmodels.api as s; assert s.OLS([1.,2.],[[1.,0.],[1.,1.]]).fit().nobs==2",
    "pandas": "import pandas as p; assert p.DataFrame({'x':[1]}).shape==(1,1)",
    "polars": "import polars as p; assert p.DataFrame({'x':[1]}).height==1",
    "pyarrow": "import pyarrow as p; assert p.array([1]).to_pylist()==[1]",
    "duckdb": "import duckdb; assert duckdb.sql('select 1').fetchone()==(1,)",
    "sympy": "import sympy as s; assert s.diff(s.Symbol('x')**2).subs('x',2)==4",
    "networkx": "import networkx as n; g=n.path_graph(3); assert n.number_connected_components(g)==1",
    "scikit-learn": "from sklearn.linear_model import LinearRegression; assert LinearRegression().fit([[0],[1]],[0,1]).predict([[2]])[0]>1.9",
    "pingouin": "import pingouin as p; assert p.ttest([1,2,3],[2,3,4]).shape[0]==1",
    "patsy": "from patsy import dmatrix; assert dmatrix('x',{'x':[1,2]}).shape==(2,2)",
    "formulaic": "from formulaic import model_matrix; import pandas as p; assert model_matrix('y ~ x',p.DataFrame({'y':[1,2],'x':[2,3]})).rhs.shape==(2,2)",
    "imbalanced-learn": "from imblearn.over_sampling import RandomOverSampler; x,y=RandomOverSampler().fit_resample([[0],[1],[2]],[0,0,1]); assert len(y)==4",
    "category-encoders": "from category_encoders import OneHotEncoder; assert OneHotEncoder().fit_transform(['a','b']).shape[0]==2",
    "feature-engine": "from feature_engine.selection import DropConstantFeatures; import pandas as p; assert DropConstantFeatures().fit_transform(p.DataFrame({'x':[1,1],'y':[1,2]})).shape[1]==1",
    "igraph": "import igraph as g; assert g.Graph.Ring(4).vcount()==4",
    "graph-tool": "import graph_tool.all as g; x=g.Graph(); x.add_vertex(); assert x.num_vertices()==1",
    "python-louvain": "import networkx as n, community as c; assert len(c.best_partition(n.path_graph(3)))==3",
    "leidenalg": "import igraph as i, leidenalg as l; assert len(l.find_partition(i.Graph.Ring(4),l.ModularityVertexPartition).membership)==4",
    "matplotlib": "import matplotlib.pyplot as p; f=p.figure(); p.close(f)",
    "seaborn": "import seaborn as s; assert s.color_palette(n_colors=2)",
    "plotly": "import plotly.graph_objects as g; assert len(g.Figure(g.Scatter(x=[1],y=[2])).data)==1",
    "bokeh": "from bokeh.plotting import figure; assert figure().x_range is not None",
    "altair": "import altair as a; assert a.Chart({'x':[1]}).mark_point() is not None",
    "pyvis": "from pyvis.network import Network; n=Network(); n.add_node(1); assert len(n.nodes)==1",
    "graphviz": "from graphviz import Digraph; assert 'digraph' in Digraph().source",
    "holoviews": "import holoviews as h; assert len(h.Scatter([(1,2),(2,3)]).data)==2",
    "nltk": "from nltk import FreqDist; assert FreqDist(['x','x'])['x']==2",
    "spacy": "import spacy; assert spacy.blank('en')('test')[0].text=='test'",
    "gensim": "from gensim.corpora import Dictionary; assert Dictionary([['x']]).token2id['x']==0",
    "textblob": "from textblob import TextBlob; assert TextBlob('good').sentiment.polarity>0",
    "rapidfuzz": "from rapidfuzz.fuzz import ratio; assert ratio('abc','abc')==100",
    "sentence-transformers": "import sentence_transformers as s; assert hasattr(s,'SentenceTransformer')",
    "torch": "import torch; assert (torch.tensor([1])+1).tolist()==[2]",
    "transformers": "import transformers as t; assert hasattr(t,'AutoTokenizer')",
    "xgboost": "import xgboost as x; m=x.XGBRegressor(n_estimators=1,max_depth=1,n_jobs=1).fit([[0],[1]],[0,1]); assert m.predict([[1]]).shape==(1,)",
    "lightgbm": "import lightgbm as l, numpy as n; d=l.Dataset(n.array([[0],[1]]),label=n.array([0.,1.])); assert l.train({'objective':'regression','verbosity':-1},d,num_boost_round=1).current_iteration()==1",
    "catboost": "from catboost import CatBoostRegressor; m=CatBoostRegressor(iterations=1,verbose=False,thread_count=1).fit([[0],[1]],[0,1]); assert len(m.predict([[1]]))==1",
    "tensorflow": "import tensorflow as t; assert int(t.constant(1).numpy())==1",
    "keras": "import keras as k; assert int(k.ops.convert_to_numpy(k.ops.add(1,2)))==3",
    "onnxruntime": "import onnxruntime as o; assert isinstance(o.get_available_providers(),list)",
    "pillow": "from PIL import Image; assert Image.new('RGB',(1,1)).size==(1,1)",
    "opencv-python-headless": "import cv2, numpy as n; assert cv2.resize(n.zeros((1,1),dtype=n.uint8),(2,2)).shape==(2,2)",
    "scikit-image": "from skimage.color import rgb2gray; import numpy as n; assert rgb2gray(n.zeros((1,1,3))).shape==(1,1)",
    "imageio": "import imageio.v3 as i, numpy as n; from io import BytesIO; b=BytesIO(); i.imwrite(b,n.zeros((1,1,3),dtype=n.uint8),extension='.png'); b.seek(0); assert i.imread(b).shape==(1,1,3)",
    "soundfile": "import soundfile as s, numpy as n; from io import BytesIO; b=BytesIO(); s.write(b,n.zeros(8),8000,format='WAV'); b.seek(0); assert len(s.read(b)[0])==8",
    "librosa": "import librosa, numpy as n; assert librosa.stft(n.zeros(1024)).shape[0]>0",
    "moviepy": "from moviepy import ColorClip; c=ColorClip((2,2),color=(0,0,0),duration=1); assert c.get_frame(0).shape==(2,2,3)",
    "pydantic": "from pydantic import BaseModel; M=type('M',(BaseModel,),{'__annotations__':{'x':int}}); assert M.model_validate({'x':1}).x==1",
    "orjson": "import orjson; assert orjson.loads(orjson.dumps({'ok':True}))=={'ok':True}",
    "openpyxl": "from openpyxl import Workbook; w=Workbook(); w.active['A1']=1; assert w.active['A1'].value==1",
    "python-docx": "from docx import Document; d=Document(); d.add_paragraph('ok'); assert d.paragraphs[0].text=='ok'",
    "pypdf": "from pypdf import PdfReader, PdfWriter; from io import BytesIO; w=PdfWriter(); w.add_blank_page(width=72,height=72); b=BytesIO(); w.write(b); b.seek(0); assert len(PdfReader(b).pages)==1",
    "python-pptx": "from pptx import Presentation; assert len(Presentation().slides)==0",
    "beautifulsoup4": "from bs4 import BeautifulSoup; assert BeautifulSoup('<p>x</p>','html.parser').p.text=='x'",
    "lxml": "from lxml import etree; assert etree.fromstring(b'<x>1</x>').text=='1'",
    "msgpack": "import msgpack; assert msgpack.unpackb(msgpack.packb({'x':1}))=={'x':1}",
    "tqdm": "from tqdm import tqdm; assert list(tqdm([1],disable=True))==[1]",
    "joblib": "import joblib; assert joblib.hash({'x':1})==joblib.hash({'x':1})",
    "dask": "import dask.array as a; assert a.ones(2).sum().compute()==2",
    "ray": "import ray; assert ray.__version__",
    "numba": "from numba import njit; f=njit(lambda x:x+1); assert f(1)==2",
    "jupyterlab": "import jupyterlab; assert jupyterlab.__version__",
    "ipykernel": "import ipykernel; assert ipykernel.__version__",
    "ipywidgets": "import ipywidgets as w; assert w.IntSlider(value=2).value==2",
    "requests": "import requests; assert requests.Request('GET','https://example.com').method=='GET'",
    "httpx": "import httpx; assert httpx.Response(200).status_code==200",
    "pytest": "import pytest; assert pytest.__version__",
}

def main() -> int:
    rows = []
    for item in LIBRARIES:
        started = time.monotonic()
        row = {**item, "status": "failed", "version": None, "error": None}
        try:
            smoke = SMOKE.get(item["name"])
            child_code = "import importlib; importlib.import_module(" + repr(item["import"]) + ")"
            if smoke:
                child_code += "; exec(" + repr(smoke) + ", {})"
            child = subprocess.run([sys.executable, "-c", child_code], capture_output=True,
                                   text=True, timeout=180, env=os.environ.copy())
            if child.returncode:
                details = (child.stderr or child.stdout).strip()
                raise RuntimeError(details[-2000:] or f"subprocess exited {child.returncode}")
            try:
                row["version"] = importlib.metadata.version(item["distribution"])
            except importlib.metadata.PackageNotFoundError:
                row["version"] = "importable; distribution metadata unavailable"
            row["status"] = "passed"
        except Exception as exc:  # report all members; don't hide import/ABI errors
            row["error"] = f"{type(exc).__name__}: {exc}"
        row["elapsed_seconds"] = round(time.monotonic() - started, 3)
        rows.append(row)
        print(f"{row['status']:6} {item['name']}: {row['version'] or row['error']}", flush=True)
    passed = sum(x["status"] == "passed" for x in rows)
    report = {"state": "completed", "python": platform.python_version(), "platform": platform.platform(),
              "architecture": platform.machine(), "total": len(rows), "smoke_test_count": len(SMOKE),
              "passed": passed, "failed": len(rows)-passed,
              "failed_libraries": [x["name"] for x in rows if x["status"] != "passed"], "libraries": rows}
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if passed == len(rows) else 1

if __name__ == "__main__":
    raise SystemExit(main())
