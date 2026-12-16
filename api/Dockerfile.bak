ARG PYTHON_VERSION=3.11.9

FROM python:${PYTHON_VERSION}-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt requirements-model.txt ./

RUN python -m pip install --no-cache-dir \
    -r requirements.txt \
    -r requirements-model.txt

RUN python -m pip check

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
