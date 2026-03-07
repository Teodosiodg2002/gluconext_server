FROM python:3.11-alpine

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código en capas separadas para que cambios en listener/ (u otros) invaliden la caché
COPY src/ ./src/

# Ejecutamos con buffer desactivado para ver logs al instante
CMD ["python", "-u", "src/main.py"]
