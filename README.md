# php-LLM-Scanner

## Requirements
- Python 3.10.13
- php
- Composer
- Redis
  - docker run --name a_redis -d -p 6379:6379 redis

## Getting started
```console
$ git clone https://github.com/mainsw/php-llm-scanner.git
$ cd php-llm-scanner
$ pip install -r requirements.txt
$ cd services
$ composer require nikic/php-parser
$ cd ..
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
$ docker build -t php-llm-scanner .
$ docker run -p 5000:5000 -it php-llm-scanner
```
