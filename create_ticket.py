# -*- coding: utf-8 -*-
from trac.env import Environment
from trac.ticket.model import Ticket
from trac.attachment import Attachment
from StringIO import StringIO
import logging
import time
import sqlite3
import re
from config import env, milestone_config, max_attempts
from worker import get_worker
logging.basicConfig(
        filename="/app/logs/logs.txt",
        filemode="a",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s: %(message)s"
    )
def add_ticket(sender, summary, description, attachments=None):
    trac_env = Environment(env)

    ticket = Ticket(trac_env)
    ticket['summary'] = summary
    ticket['description'] = description
    ticket['reporter'] = sender
    
    for organization in milestone_config["milestones"]:
        if re.match(organization['regex'], sender, re.IGNORECASE):
            ticket['milestone'] = organization['name']
            break
    owner = get_worker(sender, summary, description, ticket['milestone'])
    if owner:
        ticket['owner'] = owner
      
    for attempt in range(max_attempts):
        try:
            ticket_id = ticket.insert()
            break

        except sqlite3.OperationalError as e:
            if 'locked' not in str(e).lower() and 'busy' not in str(e).lower():
                raise

            if attempt == max_attempts - 1:
                raise

            time.sleep(2)

    if attachments:
        for filename, content in attachments:
            try:
                attachment = Attachment(trac_env, 'ticket', ticket_id)
                attachment.insert(
                    filename,
                    StringIO(content),
                    len(content)
                )
            except Exception:
                logging.exception(
                    "Не удалось добавить вложение %s к тикету %s",
                    filename,
                    ticket_id
                )

    return ticket_id
