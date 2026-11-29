# METIS「網站」目標：Proxy 管理後台（第 4 題）。網站目標會執行 CMD，平台連到 80 埠。
FROM python:3.12-slim
WORKDIR /app
COPY --chmod=0644 app.py /app/app.py
EXPOSE 80
CMD ["python3", "/app/app.py"]
