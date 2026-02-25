FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código en capas separadas para que cambios en listener/ (u otros) invaliden la caché
COPY main.py .
COPY listener/ ./listener/
COPY domain/ ./domain/
COPY routers/ ./routers/
COPY criteria/ ./criteria/

# Ejecutamos con buffer desactivado para ver logs al instante
CMD ["python", "-u", "main.py"]
