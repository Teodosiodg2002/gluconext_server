FROM python:3.9-slim

WORKDIR /app

# Instalamos librerías
RUN pip install psycopg2-binary pika

# Copiamos el código
COPY main.py .

# Ejecutamos con buffer desactivado para ver logs al instante
CMD ["python", "-u", "main.py"]
