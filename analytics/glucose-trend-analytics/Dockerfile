FROM python:3.11-alpine

WORKDIR /app

COPY gluconext-common/ ./gluconext-common/
RUN pip install --no-cache-dir ./gluconext-common/

COPY analytics/glucose-trend-analytics/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY analytics/glucose-trend-analytics/src/ ./src/

CMD ["python", "-u", "src/main.py"]
