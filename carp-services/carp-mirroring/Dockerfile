# Imagen optimizada de Python
FROM python:3.11-alpine

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código de aplicación
COPY src/ ./src/

# Healthcheck: comprobar conectividad a la BD de estado (mismas vars que en runtime)
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python -c "import os, psycopg2; psycopg2.connect(host=os.environ['MIRRORING_DB_HOST'], port=os.environ.get('MIRRORING_DB_PORT','5432'), dbname=os.environ.get('MIRRORING_DB_NAME','mirroring'), user=os.environ['MIRRORING_DB_USER'], password=os.environ['MIRRORING_DB_PASSWORD'], connect_timeout=3).close()" || exit 1

# Ejecutar
CMD ["python", "src/main.py"]
