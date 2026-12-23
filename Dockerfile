FROM python:3.13.11-slim@sha256:2b9c9803c6a287cafa0a8c917211dddd23dcd2016f049690ee5219f5d3f1636e
WORKDIR /app
COPY soc.py inventory.json ./
ENV LAB_DB=/data/lab.sqlite
RUN mkdir /data && chown 65532:65532 /data
USER 65532:65532
CMD ["python", "-u", "soc.py"]
