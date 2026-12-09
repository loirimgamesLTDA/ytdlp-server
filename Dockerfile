FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -U yt-dlp flask
WORKDIR /app
COPY servidor-ytdlp.py .
CMD ["python", "servidor-ytdlp.py"]
