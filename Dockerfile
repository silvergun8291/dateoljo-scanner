# 베이스 이미지 설정
FROM python:3.10.13

# 작업 디렉토리 설정
WORKDIR /app

# 현재 호스트 시스템의 소스 코드를 작업 디렉토리로 복사
COPY . .

# 필요한 의존성 설치 (Python)
RUN pip install -r requirements.txt

# 필요한 의존성 설치 (PHP)
RUN apt-get update && \
    apt-get install -y php && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# 필요한 의존성 설치 (Composer)
RUN php -r "copy('https://getcomposer.org/installer', 'composer-setup.php');" && \
    php composer-setup.php --install-dir=/usr/local/bin --filename=composer && \
    php -r "unlink('composer-setup.php');"

# 컨테이너가 실행될 때 실행될 명령
CMD ["python", "app.py"]