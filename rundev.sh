#!/bin/sh

echo "Stopping Docker Compose if it's running"
docker compose down

echo "Building 21 Exams bot image"
docker build -t exams_21bot:latest .

echo "Running Docker Compose"
docker compose up -d