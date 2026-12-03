
# -*- coding: utf-8 -*-

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.header import Header

from mail_parse import parse_email


def test_parse_plain_email():
    msg = MIMEText('Server is not responding', 'plain')
    msg['From'] = 'ivan@example.com'
    msg['To'] = 'support@example.com'
    msg['Subject'] = 'Server error'

    sender, subject, body, attachments = parse_email(msg.as_string())

    assert sender == 'ivan@example.com'
    assert subject == u'Server error'
    assert body == u'Server is not responding'
    assert attachments == []


def test_parse_missing_sender_and_subject():
    msg = MIMEText('Test message', 'plain')

    sender, subject, body, attachments = parse_email(msg.as_string())

    assert sender == ''
    assert subject == u''
    assert body == u'Test message'
    assert attachments == []


def test_parse_html_email():
    msg = MIMEText(
        '<html><body>Hello<b>world</b></body></html>',
        'html'
    )
    msg['From'] = 'ivan@example.com'

    sender, subject, body, attachments = parse_email(msg.as_string())

    assert body == u'Hello world'
    assert attachments == []


def test_parse_multipart_email():
    msg = MIMEMultipart('alternative')
    msg['From'] = 'ivan@example.com'
    msg['Subject'] = 'Multipart message'

    msg.attach(MIMEText('Plain text message', 'plain'))
    msg.attach(MIMEText('<b>HTML message</b>', 'html'))

    sender, subject, body, attachments = parse_email(msg.as_string())

    assert sender == 'ivan@example.com'
    assert subject == u'Multipart message'
    assert body == u'Plain text message'
    assert attachments == []


def test_parse_email_with_attachment():
    msg = MIMEMultipart()
    msg['From'] = 'ivan@example.com'
    msg['Subject'] = 'Message with attachment'

    msg.attach(MIMEText('See attached file', 'plain'))

    attachment = MIMEApplication(
        'Test file content',
        _subtype='octet-stream'
    )
    attachment.add_header(
        'Content-Disposition',
        'attachment',
        filename='report.txt'
    )
    msg.attach(attachment)

    sender, subject, body, attachments = parse_email(msg.as_string())

    assert body == u'See attached file'
    assert len(attachments) == 1
    assert attachments[0][0] == u'report.txt'
    assert attachments[0][1] == 'Test file content'


def test_parse_encoded_subject():
    msg = MIMEText('Test message', 'plain')
    msg['From'] = 'ivan@example.com'
    msg['Subject'] = Header(
        u'Ошибка сервера',
        'utf-8'
    )

    sender, subject, body, attachments = parse_email(msg.as_string())

    assert subject == u'Ошибка сервера'