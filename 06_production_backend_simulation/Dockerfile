FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY 06_production_backend_simulation ./06_production_backend_simulation

RUN pip install --no-cache-dir . asyncpg

EXPOSE 8001
CMD ["uvicorn", "sim_api.app:app", "--app-dir", "06_production_backend_simulation", "--host", "0.0.0.0", "--port", "8001"]
