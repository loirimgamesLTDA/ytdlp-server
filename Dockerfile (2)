FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg ca-certificates && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --upgrade "yt-dlp[default]" flask deno
WORKDIR /app
COPY servidor-ytdlp.py .
ENV PYTHONUNBUFFERED=1
CMD ["python", "servidor-ytdlp.py"]
