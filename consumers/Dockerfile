FROM python:3.12-slim
RUN pip install --no-cache-dir confluent-kafka==2.12.2 requests==2.32.5
COPY elasticsearch_consumer.py /app/
CMD ["python", "-u", "/app/elasticsearch_consumer.py"]
