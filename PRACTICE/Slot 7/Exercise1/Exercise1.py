from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {
        "message": "Hello from Exercise1.py !!!",
        "status": "Server is running successfully !!!"
    }

# Chạy: docker pull python:3.9.16-slim-buster
# docker images
# docker run -it image_ID /bin/bash
# docker run -it -p 9000:8000 --mount src="D:\SEM1\PPR501\PRACTICE\Slot 7",target=/api,type=bind python:3.7.13-slim-buster /bin/bash
# uvicorn Exercise1:app --reload --host 0.0.0.0 --port 8000
