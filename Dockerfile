FROM python:3.12-slim

RUN useradd --create-home --uid 10001 relay
WORKDIR /app
COPY relay/ relay/

ENV RELAY_HOST=0.0.0.0 \
    RELAY_PORT=8080 \
    RELAY_DB=/data/relay.db \
    RELAY_KEYS_FILE=/config/keys.json

USER relay
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2).status == 200 else 1)"

CMD ["python", "-m", "relay.server"]
