FROM python:3.11-alpine

WORKDIR /app

COPY gluconext-common/ ./gluconext-common/
RUN pip install --no-cache-dir ./gluconext-common/

COPY recommendation/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY recommendation/src/ ./src/

CMD ["python", "-u", "src/main.py"]
