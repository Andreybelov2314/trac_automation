import pytest
import main
import send_on_error
RAW_EMAIL_WITH_RECIPIENT = (
    "From: user@example.com\n"
    "To: support@example.com\n"
    "Subject: Original subject\n"
    "\n"
    "Original message body"
)


class FakeSMTP(object):

    def __init__(self):
        self.calls = []
        self.quit_called = False

    def sendmail(self, sender, recipient, message):
        self.calls.append((sender, recipient, message))

    def quit(self):
        self.quit_called = True


def test_main_sends_original_email_after_ticket_error(monkeypatch):
    smtp = FakeSMTP()

    monkeypatch.setattr(
        send_on_error.smtplib,
        'SMTP',
        lambda host, port: smtp
    )

    def fail_add_ticket(*args):
        raise RuntimeError('Trac unavailable')

    monkeypatch.setattr(
        main,
        'add_ticket',
        fail_add_ticket
    )

    monkeypatch.setattr(
        main,
        'parse_email',
        lambda raw_email: (
            'user@example.com',
            'Original subject',
            'Original message body',
            []
        )
    )

    monkeypatch.setattr(
        main.logging,
        'basicConfig',
        lambda **kwargs: None
    )

    with pytest.raises(RuntimeError):
        main.main(RAW_EMAIL_WITH_RECIPIENT)

    assert len(smtp.calls) == 1

    sender, recipient, message = smtp.calls[0]

    assert sender == 'user@example.com'
    assert recipient == 'support@example.com'
    assert message == RAW_EMAIL_WITH_RECIPIENT
    assert smtp.quit_called
def test_send_raw_email_preserves_original_message(monkeypatch):
    smtp = FakeSMTP()

    monkeypatch.setattr(
        send_on_error.smtplib,
        'SMTP',
        lambda host, port: smtp
    )

    send_on_error.send_raw_email(RAW_EMAIL_WITH_RECIPIENT)

    assert len(smtp.calls) == 1

    sender, recipient, message = smtp.calls[0]

    assert message == RAW_EMAIL_WITH_RECIPIENT
    assert sender == 'user@example.com'
    assert recipient == 'support@example.com'
    assert smtp.quit_called