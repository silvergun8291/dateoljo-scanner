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

Make sure to replace <local_path> with the actual path to your local source code.

```console
$ git clone https://github.com/mainsw/php-llm-scanner.git
$ cd php-llm-scanner
$ docker build -t php-llm-scanner .
$ docker run -p 5000:5000 -v <local_path>:/scan -it php-llm-scanner
```

On the scanning page, input the following to initiate scanning:

```plaintext
/scan/inside_local_path_folder
# The term "inside_local_path_folder" refers to a folder within the <local_path> directory.
```

or simply

```plaintext
/scan
```

Here, "inside_local_path_folder" refers to a folder inside your specified <local_path>.