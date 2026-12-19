FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DATABASE_PATH=/data/portal.db
ENV FLASK_DEBUG=false

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN groupadd --system appgroup \
    && useradd --system --gid appgroup appuser \
    && mkdir -p /data \
    && chown -R appuser:appgroup /app /data

USER appuser

EXPOSE 5000

CMD ["sh", "-c", "if [ ! -f \"\" ]; then python -m src.database.init_db; fi && exec waitress-serve --listen=0.0.0.0:5000 src.app:app"]
