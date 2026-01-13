FROM python:3.9.16-slim-buster

WORKDIR /api

COPY Exercise1 /api

RUN pip install --no-cache-dir fastapi uvicorn pandas

EXPOSE 8000

CMD ["uvicorn", "Exercise1:app", "--host", "0.0.0.0", "--port", "8000"]