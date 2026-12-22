# Jalankan dari folder yang berisi cangkira_web/ dan bigdata_kit/
FROM node:20-slim AS web
WORKDIR /w
COPY cangkira_web/web-source/ ./web-source/
ARG VITE_SUPABASE_URL=""
ARG VITE_SUPABASE_ANON_KEY=""
RUN cd web-source && npm ci && npm run build

FROM python:3.11-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-17-jdk-headless procps && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 app
WORKDIR /app
COPY cangkira_web/engine/requirements*.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-bigdata.txt
COPY --chown=app . .
COPY --chown=app --from=web /w/engine/web ./cangkira_web/engine/web
RUN chown app /app /app/bigdata_kit /app/cangkira_web/engine
USER app
WORKDIR /app/cangkira_web/engine
ENV PORT=7860 DEPLOY=1 BIGDATA_ONLINE=1
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT}"]
