
FROM python:3.11-slim

WORKDIR /app

RUN pip install jinja2

COPY . .

EXPOSE 3000

CMD ["python", "main.py"]