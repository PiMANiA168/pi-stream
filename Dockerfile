FROM python:3.13-slim

LABEL org.opencontainers.image.source="https://github.com/PiMANiA168/pi-stream"
LABEL org.opencontainers.image.description="円周率の桁を順に生成し、一定量たまったらダンプするスクリプト"

WORKDIR /app
COPY pi_stream.py .

RUN useradd --create-home pi
USER pi

ENTRYPOINT ["python3", "/app/pi_stream.py"]
CMD ["-n", "1000", "-o", "-"]
