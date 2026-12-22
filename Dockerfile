FROM python:3.12-slim
WORKDIR /app
COPY backup.py app.py scanner.py snapshot.json sources.json ./
COPY static ./static
RUN useradd --create-home radar && mkdir /app/data && chown radar /app/data
USER radar
ENV BIND=0.0.0.0 PYTHONUNBUFFERED=1
CMD ["python","app.py"]
