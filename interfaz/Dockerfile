FROM python:3.11.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY interfaz/requirements.txt ./interfaz/requirements.txt
RUN pip install --no-cache-dir -r interfaz/requirements.txt

COPY interfaz/ ./interfaz/

RUN adduser --disabled-password --gecos "" appuser && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health')" || exit 1

CMD ["streamlit", "run", "interfaz/app_streamlit.py", "--server.address=0.0.0.0", "--server.port=8501"]
