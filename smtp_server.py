# -*- coding: utf-8 -*-

import os
import uuid
import logging
import asyncore
import smtpd
from datetime import datetime
from config import main_smtp_host,main_smtp_port
from main import main


class MainSMTPServer(smtpd.SMTPServer):
    """Основной SMTP-сервер: принимает письма и обрабатывает их."""

    def process_message(self, peer, mailfrom, rcpttos, data, **kwargs):
        try:
            ticket_id = main(data)
            logging.info("Письмо обработано. Создан тикет №%s", ticket_id)
            return None

        except Exception:
            logging.exception("Ошибка обработки входящего письма")
            raise "451 Ошибка обработки письма"



if __name__ == "__main__":

    logging.basicConfig(
        filename="/app/logs/smtp_server.log",
        filemode="a",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s: %(message)s"
    )

    # Основной сервер
    main_server = MainSMTPServer(
        (main_smtp_host, main_smtp_port),
        None
    )


    logging.info("Основной SMTP-сервер запущен на порту 1025")
 
    asyncore.loop()
