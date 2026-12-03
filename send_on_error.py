# -*- coding: utf-8 -*-

import smtplib
import logging
from config import failed_smtp_host, failed_smtp_port
from email.parser import Parser
from email.utils import parseaddr


SMTP_HOST = failed_smtp_host
SMTP_PORT = failed_smtp_port

def send_raw_email(raw_email):
    """Отправляет исходное письмо через SMTP-сервер."""

    msg = Parser().parsestr(raw_email)

    sender = parseaddr(msg.get("From", ""))[1]
    recipient = parseaddr(msg.get("To", ""))[1]

    if not sender or not recipient:
        raise ValueError("Не удалось определить отправителя или получателя письма")

    smtp = smtplib.SMTP(SMTP_HOST, SMTP_PORT)

    try:
        smtp.sendmail(sender, recipient, raw_email)
        logging.info(
            "Исходное письмо отправлено обратно через SMTP. Получатель: %s",
            recipient
        )
    finally:
        smtp.quit()