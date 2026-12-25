FROM python:3.13-slim
WORKDIR /app
COPY . .
USER nobody
ENV HOST=0.0.0.0 PYTHONUNBUFFERED=1
CMD ["python", "10_web_app.py"]
