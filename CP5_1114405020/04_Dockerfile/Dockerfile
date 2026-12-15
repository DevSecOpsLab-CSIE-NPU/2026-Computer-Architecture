FROM php:8.0-apache

RUN apt-get update && \
    apt-get -y install libgmp-dev && \
    docker-php-ext-install gmp

RUN { echo 'memory_limit = 1024M'; echo 'max_execution_time = 300'; } > /usr/local/etc/php/conf.d/cp5-limits.ini

COPY www/ /var/www/html/
