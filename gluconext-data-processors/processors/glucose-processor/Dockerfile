FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .

# Instalamos librerías
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el código
COPY . .

# Ejecutamos con buffer desactivado para ver logs al instante
CMD ["python", "-u", "main.py"]
