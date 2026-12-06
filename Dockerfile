FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src
WORKDIR /app
COPY --chown=10001:10001 src/ ./src/
COPY --chown=10001:10001 tests/fixtures/call_safe.json ./tests/fixtures/call_safe.json
COPY --chown=10001:10001 models/voiceguard_text_baseline.json ./models/voiceguard_text_baseline.json
USER 10001:10001
ENTRYPOINT ["python", "-m", "voiceguard.postcall_cli"]
CMD ["--call", "/app/tests/fixtures/call_safe.json", "--model", "/app/models/voiceguard_text_baseline.json"]
