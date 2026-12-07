
# -*- coding: utf-8 -*-

import pytest

import create_ticket
from config import test_env
from trac.env import Environment
from trac.ticket.model import Ticket
from trac.attachment import Attachment


@pytest.fixture
def setup_ticket(monkeypatch):
    # Направляем create_ticket в тестовое Trac Environment
    monkeypatch.setattr(create_ticket, 'env', test_env)

    # Изолируем логику назначения исполнителя и этапа
    monkeypatch.setattr(
        create_ticket,
        'milestone_config',
        {'milestones': [
            {'name': 'Support', 'regex': r'@example\.com$'}
        ]}
    )

    monkeypatch.setattr(
        create_ticket,
        'get_worker',
        lambda sender, summary, description, milestone:
            'owner@example.com'
    )

    trac_env = Environment(test_env)

    return trac_env


def test_ticket_created_successfully(setup_ticket):
    trac_env = setup_ticket

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        'Test summary',
        'Test description'
    )

    # Повторно читаем тикет из настоящей БД
    ticket = Ticket(trac_env, ticket_id)

    assert ticket['summary'] == 'Test summary'
    assert ticket['description'] == 'Test description'
    assert ticket['reporter'] == 'user@example.com'
    assert ticket['milestone'] == 'Support'
    assert ticket['owner'] == 'owner@example.com'


def test_ticket_created_without_owner(setup_ticket, monkeypatch):
    trac_env = setup_ticket

    monkeypatch.setattr(
        create_ticket,
        'get_worker',
        lambda *args: None
    )

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        'Test without owner',
        'Test description'
    )

    ticket = Ticket(trac_env, ticket_id)

    assert ticket['summary'] == 'Test without owner'
    assert not ticket['owner']


def test_ticket_created_without_attachments(setup_ticket):
    trac_env = setup_ticket

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        'Test without attachments',
        'Test description',
        None
    )

    ticket = Ticket(trac_env, ticket_id)

    assert ticket.id == ticket_id


def test_attachment_added_successfully(setup_ticket):
    trac_env = setup_ticket

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        'Test with attachment',
        'Test description',
        [('report.txt', 'attachment content')]
    )

    # Проверяем вложение через настоящий Trac API
    attachment = Attachment(
        trac_env,
        'ticket',
        ticket_id,
        'report.txt'
    )

    file_obj = attachment.open()

    try:
        content = file_obj.read()
    finally:
        file_obj.close()

    assert content == 'attachment content'
    assert attachment.size == len('attachment content')
