# TFM (US #7, tarea #10): los modelos no van dentro de la imagen; se montan al arrancar, en /app/modelos.
FROM python:3.11-alpine

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

CMD ["python", "-u", "src/main.py"]
