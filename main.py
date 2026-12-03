# -*- coding: utf-8 -*-
import sys
import logging
from send_on_error import send_raw_email
from mail_parse import parse_email
from create_ticket import add_ticket


def main(raw_email):
    """Обрабатывает входящее письмо и создаёт тикет."""

    logging.basicConfig(
        filename="/app/logs/logs.txt",
        filemode="a",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s: %(message)s"
    )

    try:
        sender, subject, body, attachments = parse_email(raw_email)

        ticket_id = add_ticket(
            sender,
            subject,
            body,
            attachments
        )

        logging.info(
            "Создан тикет №%s. Отправитель: %s. Вложений: %s",
            ticket_id,
            sender,
            len(attachments)
        )

        return ticket_id

    except Exception:
        logging.exception("Ошибка при обработке письма")
        send_raw_email(raw_email=raw_email)
        raise


if __name__ == '__main__':
    raw_email = sys.stdin.read()

    ticket_id = main(raw_email)

