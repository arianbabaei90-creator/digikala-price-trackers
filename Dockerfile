FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirpments.txt .
RUN pip install --no-cache-dir -r requirpments.txt -i https://mirror-pypi.runflare.com/simple
COPY . .
CMD ["uvicorn","api:app","--host","0.0.0.0","--port","8000"]
