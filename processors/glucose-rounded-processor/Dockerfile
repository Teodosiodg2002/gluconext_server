FROM python:3.11-alpine

WORKDIR /app

COPY gluconext-common/ ./gluconext-common/
RUN pip install --no-cache-dir ./gluconext-common/

COPY processors/glucose-rounded-processor/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY processors/glucose-rounded-processor/src/ ./src/

CMD ["python", "-u", "src/main.py"]
