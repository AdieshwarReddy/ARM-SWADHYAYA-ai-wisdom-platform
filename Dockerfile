# Single-Container Full-Stack Build (Render Free Docker / Local Docker, Non-Root, ₹0 Tier)
FROM node:20-slim AS frontend-builder
WORKDIR /web
COPY frontend_react/package.json ./
RUN npm install --no-audit --no-fund
COPY frontend_react/ ./
RUN npm run build

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=7860

WORKDIR /app

RUN useradd --create-home --shell /bin/bash adhiuser

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r /app/requirements.txt

COPY . /app
COPY --from=frontend-builder /web/dist /app/frontend_react/dist
RUN chown -R adhiuser:adhiuser /app

USER adhiuser
EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"PORT\", \"7860\")}/ready', timeout=4)" || exit 1

CMD ["python", "run_api.py", "--host", "0.0.0.0", "--workers", "1"]
