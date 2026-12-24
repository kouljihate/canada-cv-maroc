FROM python:3.12-slim

# Website + admin area. Standard library + pymongo (request form stored in MongoDB).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=80 \
    APP_VERSION=2.0.3 \
    SITE_DATA_PATH=/app/data/site.json

WORKDIR /app

COPY server.py admin.html index.html ./
COPY static/ ./static/
RUN pip install --no-cache-dir "pymongo>=4.6,<5" "dnspython>=2.4" && mkdir -p /app/data

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1/health', timeout=2).status == 200 else 1)"

CMD ["python", "server.py"]
