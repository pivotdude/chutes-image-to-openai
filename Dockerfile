FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PATH="/home/appuser/venv/bin:$PATH"

WORKDIR /app

RUN useradd --create-home --uid 10001 --shell /usr/sbin/nologin appuser \
    && python -m venv /home/appuser/venv \
    && chown -R appuser:appuser /app /home/appuser

USER appuser

COPY --chown=appuser:appuser requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=appuser:appuser src ./src
COPY --chown=appuser:appuser proxy.py ./

EXPOSE 8001

CMD ["uvicorn", "chutes_proxy.app:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8001"]
