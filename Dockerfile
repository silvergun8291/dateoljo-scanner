# 베이스 이미지 설정
FROM python:3.10.13

# 작업 디렉토리 설정
WORKDIR /app

# 현재 호스트 시스템의 소스 코드를 작업 디렉토리로 복사
COPY . .

# 필요한 의존성 설치 (Python)
RUN pip install -r requirements.txt

# 필요한 의존성 설치 (PHP 및 Composer)
RUN apt-get update && \
    apt-get install -y php && \
    apt-get install -y unzip && \
    php -r "copy('https://getcomposer.org/installer', 'composer-setup.php');" && \
    php composer-setup.php --install-dir=/usr/local/bin --filename=composer && \
    php -r "unlink('composer-setup.php');" && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Redis 설치
RUN apt-get update && \
    apt-get install -y redis-server && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Flask 서버 실행 및 5000번 포트 열기
EXPOSE 5000

# 마운트 추가
VOLUME ["/scan"]

# Celery 백그라운드 실행
CMD redis-server --daemonize yes && \
    pip install -r requirements.txt && \
    cd services && \
    composer require nikic/php-parser && \
    cd .. && \
    celery -A celery_worker.celery worker --loglevel=info --pool=solo & \
    sleep 5 && \
    python app.py