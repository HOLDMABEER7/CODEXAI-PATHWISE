FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TRAIL_DB=/data/training.sqlite3 PORT=8000
WORKDIR /app
RUN useradd -u 10001 -m trainer && mkdir /data && chown trainer:trainer /data
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY app.py .
USER trainer
RUN python app.py --test
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['PORT']+'/health',timeout=3)"
CMD ["python", "app.py", "--serve"]
# AlgoTrail container setup
