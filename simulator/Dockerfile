FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir requests==2.32.5
COPY simulator ./simulator
CMD ["python", "-m", "simulator.generator"]
