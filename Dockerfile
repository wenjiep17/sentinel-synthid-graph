FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY configs ./configs
RUN pip install --no-cache-dir .
COPY . .
CMD ["sentinel-synthid", "run", "--config", "configs/default.yaml"]
