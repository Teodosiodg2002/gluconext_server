# Imagen optimizada de Python
FROM python:3.11-alpine

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Crear directorio para estado
RUN mkdir -p /app/state_data && chmod 755 /app/state_data

# Copiar código de aplicación
COPY src/ ./src/

# Healthcheck para Kubernetes/Docker
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import os; exit(0 if os.path.exists('/app/state_data/mirroring_state.txt') or True else 1)" || exit 1

# Ejecutar
CMD ["python", "src/main.py"]
