
# -*- coding: utf-8 -*-

import os
import yaml
import pytest

from worker import load_owners, find_owner_by_text


@pytest.fixture
def owners_config():
    project_dir = os.path.dirname(os.path.dirname(__file__))
    config_path = os.path.join(project_dir, 'owners.yaml')

    with open(config_path, 'r') as file:
        return yaml.safe_load(file)


@pytest.fixture
def real_owners(owners_config):
    return load_owners(owners_config)


@pytest.fixture
def test_owners():
    config = {
        'owners': [
            {
                'Иван': {
                    'email': 'ivan@example.com',
                    'milestones': ['Support'],
                    'keywords': ['server', 'database', 'error']
                }
            },
            {
                'Петр': {
                    'email': 'petr@example.com',
                    'milestones': ['Support', 'Development'],
                    'keywords': ['python', 'api', 'fastapi']
                }
            }
        ]
    }

    return load_owners(config)


def test_load_real_owners(real_owners):
    assert len(real_owners) > 0

    for owner in real_owners:
        assert owner['name']
        assert owner['email']
        assert isinstance(owner['milestones'], list)
        assert isinstance(owner['keywords'], list)


def test_keyword_threshold_reached(test_owners):
    result = find_owner_by_text(
        'Ошибка',
        'server database error',
        test_owners,
        3,
        'Support'
    )

    assert result == 'ivan@example.com'


def test_keyword_threshold_not_reached(test_owners):
    result = find_owner_by_text(
        'Вопрос',
        'Не работает приложение',
        test_owners,
        3,
        'Support'
    )

    # При недостаточном количестве совпадений
    # выбирается первый владелец указанного milestone.
    assert result == 'ivan@example.com'


def test_milestone_filtering(test_owners):
    result = find_owner_by_text(
        'Ошибка',
        'python api fastapi',
        test_owners,
        3,
        'Development'
    )

    assert result == 'petr@example.com'


def test_owner_with_highest_score(test_owners):
    result = find_owner_by_text(
        'Ошибка',
        'python api fastapi server',
        test_owners,
        3,
        'Support'
    )

    assert result == 'petr@example.com'


def test_tie_returns_first_owner(test_owners):
    result = find_owner_by_text(
        'Ошибка',
        'server python',
        test_owners,
        1,
        'Support'
    )

    assert result == 'ivan@example.com'


def test_no_owner_for_milestone(test_owners):
    result = find_owner_by_text(
        'Вопрос',
        'server database error',
        test_owners,
        3,
        'Unknown'
    )

    assert result is None


def test_case_insensitive_keywords(test_owners):
    result = find_owner_by_text(
        'Ошибка',
        'SERVER DATABASE ERROR',
        test_owners,
        3,
        'Support'
    )

    assert result == 'ivan@example.com'
"""

1. **Загрузка владельцев** — корректно ли читаются реальные данные из `owners.yaml`.
2. **Достижение порога совпадений** — выбирается ли владелец, набравший необходимое количество совпадений ключевых слов.
3. **Недостаточное количество совпадений** — срабатывает ли выбор первого владельца соответствующего milestone.
4. **Фильтрация по milestone** — учитываются ли только владельцы, связанные с указанным milestone.
5. **Выбор владельца с наибольшим количеством совпадений**.
6. **Разрешение ничьей** — выбирается ли первый владелец при равном количестве совпадений.
7. **Отсутствие владельца для milestone** — возвращается ли `None`.
8. **Регистронезависимый поиск** — находятся ли ключевые слова независимо от регистра букв."""