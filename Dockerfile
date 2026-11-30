FROM python:3.12-slim
WORKDIR /app
COPY app.py engine.py ./
COPY static ./static
COPY data ./data
RUN useradd -m edvo
USER edvo
EXPOSE 8000
CMD ["python", "app.py"]
