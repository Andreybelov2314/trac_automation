# -*- coding: utf-8 -*-

import main
import create_ticket
import send_on_error

from config import test_env
from trac.env import Environment
from trac.ticket.model import Ticket
from trac.attachment import Attachment

RAW_EMAIL = "From: user@example.com\nSubject: Test\n\nTest message"


def test_main_success(monkeypatch):
    parsed_data = (
        "user@example.com",
        "Test subject",
        "Test body",
        [("file.txt", "content")]
    )

    calls = {}

    def fake_parse_email(raw_email):
        calls['raw_email'] = raw_email
        return parsed_data

    def fake_add_ticket(sender, subject, body, attachments):
        calls['ticket_data'] = (sender, subject, body, attachments)
        return 123

    def fake_send_raw_email(**kwargs):
        raise AssertionError("Email must not be sent on success")

    monkeypatch.setattr(main, 'parse_email', fake_parse_email)
    monkeypatch.setattr(main, 'add_ticket', fake_add_ticket)
    monkeypatch.setattr(main, 'send_raw_email', fake_send_raw_email)
    monkeypatch.setattr(main.logging, 'basicConfig', lambda **kwargs: None)

    result = main.main(RAW_EMAIL)

    assert result == 123
    assert calls['raw_email'] == RAW_EMAIL
    assert calls['ticket_data'] == parsed_data


def test_main_parse_error(monkeypatch):
    calls = []

    def fake_parse_email(raw_email):
        raise ValueError("Parse error")

    def fake_send_raw_email(**kwargs):
        calls.append(kwargs['raw_email'])

    monkeypatch.setattr(main, 'parse_email', fake_parse_email)
    monkeypatch.setattr(main, 'send_raw_email', fake_send_raw_email)
    monkeypatch.setattr(main.logging, 'basicConfig', lambda **kwargs: None)

    try:
        main.main(RAW_EMAIL)
        assert False, "Expected ValueError"
    except ValueError:
        pass

    assert calls == [RAW_EMAIL]


def test_main_ticket_error(monkeypatch):
    calls = []

    def fake_parse_email(raw_email):
        return (
            "user@example.com",
            "Test subject",
            "Test body",
            []
        )

    def fake_add_ticket(sender, subject, body, attachments):
        raise RuntimeError("Ticket creation error")

    def fake_send_raw_email(**kwargs):
        calls.append(kwargs['raw_email'])

    monkeypatch.setattr(main, 'parse_email', fake_parse_email)
    monkeypatch.setattr(main, 'add_ticket', fake_add_ticket)
    monkeypatch.setattr(main, 'send_raw_email', fake_send_raw_email)
    monkeypatch.setattr(main.logging, 'basicConfig', lambda **kwargs: None)

    try:
        main.main(RAW_EMAIL)
        assert False, "Expected RuntimeError"
    except RuntimeError:
        pass

    assert calls == [RAW_EMAIL]


def test_main_reraises_error_if_sending_fails(monkeypatch):
    def fake_parse_email(raw_email):
        raise ValueError("Parse error")

    def fake_send_raw_email(**kwargs):
        raise RuntimeError("SMTP error")

    monkeypatch.setattr(main, 'parse_email', fake_parse_email)
    monkeypatch.setattr(main, 'send_raw_email', fake_send_raw_email)
    monkeypatch.setattr(main.logging, 'basicConfig', lambda **kwargs: None)

    try:
        main.main(RAW_EMAIL)
        assert False, "Expected RuntimeError"
    except RuntimeError as error:
        assert str(error) == "SMTP error"
def test_main_success_with_multiple_attachments(monkeypatch):
    trac_env_path = test_env

    monkeypatch.setattr(
        create_ticket,
        'env',
        trac_env_path
    )

    monkeypatch.setattr(
        create_ticket,
        'milestone_config',
        {'milestones': [
            {'name': 'Support', 'regex': r'.*@example\.com$'}
        ]}
    )

    monkeypatch.setattr(
        create_ticket,
        'get_worker',
        lambda *args: None
    )

    attachments = [
        ('first.txt', 'first content'),
        ('second.txt', 'second content'),
        ('third.txt', 'third content')
    ]

    monkeypatch.setattr(
        main,
        'parse_email',
        lambda raw_email: (
            'user@example.com',
            'Multiple attachments',
            'Test body',
            attachments
        )
    )

    monkeypatch.setattr(
        main.logging,
        'basicConfig',
        lambda **kwargs: None
    )

    def fail_smtp(**kwargs):
        raise AssertionError('SMTP must not be called')

    monkeypatch.setattr(
        main,
        'send_raw_email',
        fail_smtp
    )

    ticket_id = main.main(RAW_EMAIL)

    trac_env = Environment(trac_env_path)
    ticket = Ticket(trac_env, ticket_id)

    assert ticket['summary'] == 'Multiple attachments'

    for filename, expected_content in attachments:
        attachment = Attachment(
            trac_env,
            'ticket',
            ticket_id,
            filename
        )

        file_obj = attachment.open()

        try:
            assert file_obj.read() == expected_content
        finally:
            file_obj.close()