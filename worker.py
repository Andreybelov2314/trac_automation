
# -*- coding: utf-8 -*-
import re

from config import owners_config, threshold


def load_owners(owners_config):
    owners = []

    for owner_file in owners_config['owners']:
        for name, owner in owner_file.items():
            owners.append({
                'name': name,
                'email': owner['email'],
                'milestones': owner['milestones'],
                'keywords': [
                    re.compile(re.escape(word), re.I)
                    for word in owner['keywords']
                ],
                'direct_keywords': [
                        re.compile(re.escape(word), re.I)
                        for word in owner.get('direct_keywords', [])
                    ]
            })

    return owners


def find_owner_by_text(subject, body, owners, threshold, milestone):
    text = (subject or '') + ' ' + (body or '')
    results = []

    for owner in owners:
        # Учитываем только владельцев текущего milestone
        if any(pattern.search(text) for pattern in owner['direct_keywords']):
            return owner['email']

        # Одно найденное ключевое слово = 1 балл
        score = sum(
            1
            for pattern in owner['keywords']
            if pattern.search(text)
        )

        results.append((score, owner['email']))

    if not results:
        return None

    # Выбираем владельца с наибольшим количеством совпадений
    best_score, best_email = max(
        results,
        key=lambda item: item[0]
    )

    if best_score >= threshold:
        return best_email

    # Если порог не достигнут, назначаем владельца по milestone
    return find_owner_by_milestone(milestone, owners)


def find_owner_by_milestone(milestone, owners):
    for owner in owners:
        if milestone in owner['milestones']:
            return owner['email']

    return None


def get_worker(sender, subject, body, milestone):
    owners = load_owners(owners_config)

    return find_owner_by_text(
        subject,
        body,
        owners,
        threshold,
        milestone
    )
