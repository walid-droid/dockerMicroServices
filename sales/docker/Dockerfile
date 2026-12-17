# base image with Python
FROM python:3.14-slim

# working directory inside the container
WORKDIR /app

# 1. dependencies file first (changes rarely, so it gets cached)
COPY requirements.txt ./

# 2. install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 3. install OpenTelemetry instrumentation for the packages above
RUN opentelemetry-bootstrap --action=install

# 4. application code last (changes often)
COPY src/ ./src/

# port used by the app
EXPOSE 5001

# command run when the container starts
CMD ["python", "src/app.py"]