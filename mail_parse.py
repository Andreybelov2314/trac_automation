
# -*- coding: utf-8 -*-

from email.parser import Parser
from email.utils import parseaddr
from email.header import make_header, decode_header
from HTMLParser import HTMLParser


class HTMLTextExtractor(HTMLParser):
    """Извлекает обычный текст из HTML."""

    def __init__(self):
        HTMLParser.__init__(self)
        self.text = []

    def handle_data(self, data):
        self.text.append(data)

    def get_text(self):
        return u" ".join(self.text)


def parse_email(raw_email):
    """Извлекает отправителя, тему, текст и вложения письма."""

    msg = Parser().parsestr(raw_email)

    sender = parseaddr(msg.get("From", ""))[1]

    raw_subject = msg.get("Subject", "")
    subject = unicode(make_header(decode_header(raw_subject)))

    body = u""
    html_body = None
    attachments = []

    for part in msg.walk():
        content_type = part.get_content_type()
        disposition = part.get("Content-Disposition", "")

        # Извлекаем вложения
        if disposition.startswith("attachment") or part.get_filename():
            filename = part.get_filename()

            if filename:
                filename = unicode(
                    make_header(decode_header(filename))
                )

                payload = part.get_payload(decode=True)

                if payload is not None:
                    attachments.append((filename, payload))

            continue

        # Извлекаем текст письма
        if content_type in ("text/plain", "text/html"):
            payload = part.get_payload(decode=True)

            if payload is not None:
                charset = part.get_content_charset() or "utf-8"
                text = payload.decode(charset, "replace")

                if content_type == "text/plain" and not body:
                    body = text

                elif content_type == "text/html" and html_body is None:
                    html_body = text

    # Если text/plain отсутствует, используем HTML
    if not body and html_body:
        extractor = HTMLTextExtractor()
        extractor.feed(html_body)
        body = extractor.get_text()

    return sender, subject, body, attachments
