# php-LLM-Scanner

## Requirements
- Python 3.10.13
- php
- Composer
- Redis
  - docker run --name redis -d -p 6379:6379 redis
- PostgreSQL
  - docker run --name postgres -e POSTGRES_DB=scandb -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres

## Getting started
```console
$ git clone https://github.com/mainsw/php-llm-scanner.git
$ cd php-llm-scanner
$ pip install -r requirements.txt
$ cd services
$ composer install
$ cd ..
$ docker run --name redis -d -p 6379:6379 redis
$ docker run --name postgres -e POSTGRES_DB=scandb -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres
$ celery -A celery_worker.celery worker --loglevel=info --pool=solo
$ python app.py
```
- Frontend
  - http://localhost:5000/dashboard
- API Docs
  - http://localhost:5000

## Docker

```console
$ git clone https://github.com/mainsw/php-llm-scanner.git
$ cd php-llm-scanner
```

Modify docker-compose.yml

Make sure to replace \<YOUR_LOCAL_PATH> with the actual path to your local source code folder.

```yml
version: '3'

services:
  flask-api:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - "<YOUR_LOCAL_PATH>:/scan"
```

```console
$ docker-compose up --build
```

On the scanning page, input the following to initiate scanning:

```plaintext
/scan/inside_folder
```
Same as /\<YOUR_LOCAL_PATH>/inside_folder

```plaintext
/scan
```
Same as /\<YOUR_LOCAL_PATH>