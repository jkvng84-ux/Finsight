FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV QT_QPA_PLATFORM=offscreen
CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-v"]
