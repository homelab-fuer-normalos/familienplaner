FROM alpine:3.22
RUN apk add --no-cache python3 py3-pillow py3-numpy tesseract-ocr tesseract-ocr-data-deu
COPY fotoleser.py /fotoleser.py
CMD ["python3", "-u", "/fotoleser.py"]
