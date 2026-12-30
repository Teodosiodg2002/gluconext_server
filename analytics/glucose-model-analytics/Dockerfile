# TFM (US #7, tarea #11): como glucose-weight-linear-analytics, con otro Python. TensorFlow no tiene paquete para
# alpine, y el NumPy que necesita pide Python 3.12. Los modelos no van dentro: los da el selector.
FROM python:3.12-slim

WORKDIR /app

# TensorFlow solo escribe sus errores.
ENV TF_CPP_MIN_LOG_LEVEL=2

COPY gluconext-common/ ./gluconext-common/
RUN pip install --no-cache-dir ./gluconext-common/

COPY analytics/glucose-model-analytics/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY analytics/glucose-model-analytics/src/ ./src/

CMD ["python", "-u", "src/main.py"]
