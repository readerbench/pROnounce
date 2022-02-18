FROM kaldi

WORKDIR /app

COPY install.sh requirements.txt ./
RUN ./install.sh

WORKDIR /app/src

EXPOSE 5000
CMD waitress-serve --port 5000 --call api:create_app
