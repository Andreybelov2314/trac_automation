# -*- coding: utf-8 -*-

import main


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