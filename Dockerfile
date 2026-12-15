FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PORT=7860
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg graphviz libgomp1 libsndfile1 libgl1 libglib2.0-0 build-essential \
    && rm -rf /var/lib/apt/lists/*
COPY requirements-core.txt requirements-optional.txt requirements-media.txt requirements-ai.txt requirements-all.txt ./
RUN python -m pip install --no-cache-dir -r requirements-all.txt
COPY app.py library_catalog.py verify_all.py .
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-7860}"]
