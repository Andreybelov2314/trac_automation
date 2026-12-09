
# -*- coding: utf-8 -*-

import pytest
import sqlite3
from trac.core import TracError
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
            {'name': 'Support', 'regex': r'.*@example\.com$'}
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
    trac_env.config.set('ticket', 'default_owner', '')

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
def test_ticket_created_with_empty_summary(setup_ticket):
    trac_env = setup_ticket

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        '',
        'Test description'
    )

    ticket = Ticket(trac_env, ticket_id)

    assert ticket['summary'] == ''
    assert ticket['description'] == 'Test description'
def test_ticket_created_with_empty_description(setup_ticket):
    trac_env = setup_ticket

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        'Test summary',
        ''
    )

    ticket = Ticket(trac_env, ticket_id)

    assert ticket['summary'] == 'Test summary'
    assert ticket['description'] == ''


def test_ticket_created_with_long_description(setup_ticket):
    trac_env = setup_ticket

    description = 'A' * 10000

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        'Long description',
        description
    )

    ticket = Ticket(trac_env, ticket_id)

    assert ticket['description'] == description


def test_trac_environment_unavailable(monkeypatch, tmpdir):
    unavailable_env = str(tmpdir.join('missing_trac_env'))

    monkeypatch.setattr(create_ticket, 'env', unavailable_env)

    with pytest.raises(TracError):
        create_ticket.add_ticket(
            'user@example.com',
            'Test summary',
            'Test description'
        )


def test_ticket_insert_error(setup_ticket, monkeypatch):
    def fail_insert(self):
        raise sqlite3.OperationalError('disk I/O error')

    monkeypatch.setattr(
        create_ticket.Ticket,
        'insert',
        fail_insert
    )

    with pytest.raises(sqlite3.OperationalError):
        create_ticket.add_ticket(
            'user@example.com',
            'Test summary',
            'Test description'
        )


def test_ticket_created_when_attachment_fails(
    setup_ticket,
    monkeypatch
):
    trac_env = setup_ticket

    def fail_attachment_insert(
        self,
        filename,
        fileobj,
        size,
        *args,
        **kwargs
    ):
        raise IOError('Attachment save error')

    monkeypatch.setattr(
        create_ticket.Attachment,
        'insert',
        fail_attachment_insert
    )

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        'Ticket with broken attachment',
        'Test description',
        [('broken.txt', 'content')]
    )

    # Ошибка вложения не должна отменять создание тикета.
    ticket = Ticket(trac_env, ticket_id)

    assert ticket.id == ticket_id
    assert ticket['summary'] == 'Ticket with broken attachment'


def test_multiple_attachments_continue_after_one_failure(
    setup_ticket,
    monkeypatch
):
    trac_env = setup_ticket

    original_insert = create_ticket.Attachment.insert

    def insert_with_failure(
        self,
        filename,
        fileobj,
        size,
        *args,
        **kwargs
    ):
        if filename == 'broken.txt':
            raise IOError('Attachment save error')

        return original_insert(
            self,
            filename,
            fileobj,
            size,
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        create_ticket.Attachment,
        'insert',
        insert_with_failure
    )

    ticket_id = create_ticket.add_ticket(
        'user@example.com',
        'Several attachments',
        'Test description',
        [
            ('first.txt', 'first content'),
            ('broken.txt', 'broken content'),
            ('last.txt', 'last content')
        ]
    )

    ticket = Ticket(trac_env, ticket_id)

    assert ticket.id == ticket_id

    # Проверяем, что первое вложение сохранилось.
    first_attachment = Attachment(
        trac_env,
        'ticket',
        ticket_id,
        'first.txt'
    )

    first_file = first_attachment.open()
    try:
        assert first_file.read() == 'first content'
    finally:
        first_file.close()

    # Проверяем, что ошибка среднего вложения
    # не помешала сохранению последнего.
    last_attachment = Attachment(
        trac_env,
        'ticket',
        ticket_id,
        'last.txt'
    )

    last_file = last_attachment.open()
    try:
        assert last_file.read() == 'last content'
    finally:
        last_file.close()