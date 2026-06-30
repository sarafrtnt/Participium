FROM python:3.12-slim

WORKDIR /usr/src/app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=wsgi:app
ENV HOST=0.0.0.0
ENV PORT=5050

COPY src/backend/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY src/backend/ .

EXPOSE 5050

CMD ["sh", "-c", "flask --app wsgi:app run --host=${HOST} --port=${PORT} --without-threads"]