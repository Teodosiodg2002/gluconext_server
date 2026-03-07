FROM python:3.11-alpine

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Ejecutamos con buffer desactivado para ver logs al instante
CMD ["python", "-u", "src/main.py"]
