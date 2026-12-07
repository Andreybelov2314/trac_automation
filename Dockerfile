
FROM python:2.7.16

WORKDIR /app

# Установка зависимостей
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Установка Trac 1.3.3 для использования его Python API
COPY trac-trac-1.3.3/ /tmp/trac-src/
RUN cd /tmp/trac-src \
    && python setup.py install \
    && rm -rf /tmp/trac-src

# Копирование файлов приложения
COPY main.py search_keywords.py config.py worker.py mail_parse.py create_ticket.py smtp_server.py send_on_error.py milestone.yaml owners.yaml /app/
COPY owners/ /app/owners/
COPY milestones/ /app/milestones/
COPY tests/ /app/tests/
# Путь к подключённому окружению Trac
ENV TRAC_ENV=/var/trac
ENV TEST_TRAC_ENV=/var/trac-test
# Каталоги для логов и ошибочных писем
RUN mkdir -p /app/logs /app/failed_emails
RUN mkdir -p /var/trac-test
# SMTP
EXPOSE 1025

# Постоянное хранение логов и ошибочных писем
VOLUME ["/app/logs", "/var/trac-test"]

# Запуск SMTP-сервера
CMD ["python", "/app/smtp_server.py"]