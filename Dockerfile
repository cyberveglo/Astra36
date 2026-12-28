FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir --no-deps yt-dlp==2026.12.12
RUN useradd -u 10001 -M astra && mkdir /data && chown astra /data
COPY --chmod=644 bot.py tiktok.py ./
ENV PYTHONDONTWRITEBYTECODE=1 BOT_DATA=/data
USER astra
ENTRYPOINT ["python","-u","bot.py"]
