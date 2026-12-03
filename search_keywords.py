
# -*- coding: utf-8 -*-

import sqlite3
import re
import os
from collections import Counter
import pymorphy2
from config import DB_PATH, OUTPUT_DIR


morph = pymorphy2.MorphAnalyzer()


def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT owner
        FROM ticket
        WHERE owner IS NOT NULL AND owner != ''
    """)

    owners = cursor.fetchall()

    for owner_row in owners:
        owner = owner_row[0]

        cursor.execute("""
            SELECT summary, description
            FROM ticket
            WHERE owner = ?
            ORDER BY time DESC
            LIMIT 50
        """, (owner,))

        tickets = cursor.fetchall()
        words = []

        for summary, description in tickets:
            text = (summary or '') + ' ' + (description or '')
            found_words = re.findall(ur'[А-Яа-яЁёA-Za-z]+', text.lower())
            for word in found_words:
                if len(word) > 3:
                    normal_word = morph.parse(word)[0].normal_form
                    words.append(normal_word)

        counter = Counter(words)
        top_words = counter.most_common(7)

        filename = os.path.join(
            OUTPUT_DIR,
            str(owner).replace('/', '_') + '.txt'
        )

        with open(filename, 'w') as file:
            file.write('Owner: %s\n' % owner.encode('utf-8'))

            for word, count in top_words:
                file.write('%s: %s\n' % (word.encode('utf-8'), count))

        print('Processed: %s' % owner.encode('utf-8'))

    conn.close()


if __name__ == '__main__':
    main()
