"""Gunicorn reads this file by itself when it starts in this folder."""

import os


def on_starting(server):
    """Create or update the tables before the first visitor, so a new database needs no extra step."""
    import django
    from django.core.management import call_command
    from django.db import OperationalError, connections

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
    django.setup()
    try:
        call_command('migrate', interactive=False)
    except OperationalError as error:
        # The public pages work without a database, so start anyway and say what is wrong
        server.log.error('Cannot reach the database, so sign-in, chat and booking are off: %s', error)
    finally:
        connections.close_all()
