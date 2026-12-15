FROM python:latest
ADD . /app
WORKDIR /app
RUN apt-get update && apt-get install -y curl
RUN pip install -r requirements.txt
EXPOSE 5000
CMD python app.py
