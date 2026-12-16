FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY demo/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && pip check \
    && groupadd --gid 10001 fixbyte && useradd --uid 10001 --gid fixbyte --no-create-home fixbyte
COPY fixbyte_community ./fixbyte_community
COPY demo ./demo
USER 10001
EXPOSE 10000
CMD ["sh", "-c", "exec uvicorn demo.app:app --host 0.0.0.0 --port ${PORT:-10000} --no-access-log"]
