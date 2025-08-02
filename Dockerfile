FROM python:3.13-slim AS compile-image
RUN apt-get update
RUN apt-get install -y --no-install-recommends build-essential gcc

WORKDIR /usr/app

COPY requirements.txt .
RUN pip install --user -r requirements.txt

FROM python:3.13-slim AS run-image
COPY --from=compile-image /root/.local /root/.local

WORKDIR /usr/app

COPY bot/ bot/

# Make sure scripts in .local are usable:
ENV PYTHONUNBUFFERED=1 PATH=/root/.local/bin:$PATH
CMD ["python", "-m", "bot"]