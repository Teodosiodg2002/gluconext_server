# Imagen optimizada de Python
FROM python:3.11-alpine

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código de aplicación
COPY src/ ./src/

# Ejecutar
CMD ["python", "src/main.py"]
