# -*- coding: utf-8 -*-

import yaml
import os


from yamlinclude import YamlIncludeConstructor
env = os.environ.get('TRAC_ENV', '/var/trac')#путь к виртуальному окружению трака на сервере. 
# В докер файле надо в TRAC_ENV задать путь к виртуальному окружению Трака
YamlIncludeConstructor.add_to_loader_class(
    yaml.SafeLoader,
    "!inc",
    base_dir="/app"
)
threshold=3 #необходимое кол-во совпадений ключевых слов
max_attempts=5
DB_PATH = os.path.join(env, 'db', 'trac.db')#где в траке лежит бд
test_env = os.environ.get('TEST_TRAC_ENV', '/var/trac-test')#тестовое бд, trac-admin /var/trac-test initenv
"/app/keyword_reports"#куда запишутся данные
main_smtp_host="0.0.0.0"#адрес сервера на котором висит скрипт
main_smtp_port=1025#порт сервера скрипта
failed_smtp_host="127.0.0.1"#куда возвращать письмо при ошибке
failed_smtp_port=1026#порт куда возвращать письмо при ошиьке
with open("/app/owners.yaml", "r") as file:
    owners_config = yaml.safe_load(file) 


with open("/app/milestone.yaml", "r") as file:
    milestone_config = yaml.safe_load(file) 

"""WORKDIR /app

# Запуск SMTP-сервера
CMD ["python", "/app/smtp_server.py"]-запуск скрипта в докере"""