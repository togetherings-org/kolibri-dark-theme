"""Each person's choice, kept with their Kolibri account.

The account is stored by its Kolibri id (a 32-character hex string) rather than a foreign key, so this migration never
depends on the migration history of Kolibri's own apps. It stays on the device where it was chosen: Kolibri's sync
between devices only carries Kolibri's own records.
"""
from django.db import models

CHOICES = ("auto", "light", "dark")
DEFAULT = "auto"


class ThemeChoice(models.Model):
    user_id = models.CharField(max_length=32, unique=True)
    choice = models.CharField(max_length=5, default=DEFAULT)
    changed_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "%s: %s" % (self.user_id, self.choice)
