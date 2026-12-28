"""Gunicorn reads this file by itself when it starts in this folder."""

import os

timeout = 90  # An AI answer can take a minute. The usual limit of 30 seconds would cut it off
threads = 4


def on_starting(server):
    """Update the tables and load every page's code before the first visitor.

    On a free server that loading takes longer than one request may last, so it can't wait for the first visit.
    """
    import django
    from django.core.management import call_command
    from django.db import OperationalError, connections
    from django.urls import get_resolver

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
    django.setup()
    get_resolver().url_patterns
    try:
        call_command('migrate', interactive=False)
    except OperationalError as error:
        # The public pages work without a database, so start anyway and say what is wrong
        server.log.error('Cannot reach the database, so sign-in, chat and booking are off: %s', error)
    finally:
        connections.close_all()
    if os.getenv('CHECK_AI') == '1':
        call_command('check_ai')
