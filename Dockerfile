FROM python:3.13.5-slim

WORKDIR /app

RUN apt-get update && apt-get install -y libmagic1 && apt-get clean && rm -rf /var/lib/apt/lists/*

COPY requirements/prod.txt .
RUN pip install --no-cache-dir -r prod.txt

COPY . .

CMD ["python", "-m", "src.main"]
