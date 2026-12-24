"""Each person's choices, kept with their Kolibri account: the theme, and whether channel cards are tidy.

The account is stored by its Kolibri id (a 32-character hex string) rather than a foreign key, so this migration never
depends on the migration history of Kolibri's own apps. It stays on the device where it was chosen: Kolibri's sync
between devices only carries Kolibri's own records.
"""
from django.db import models

CHOICES = ("auto", "light", "dark")
DEFAULT = "auto"
TIDY_CARDS_DEFAULT = True


class ThemeChoice(models.Model):
    user_id = models.CharField(max_length=32, unique=True)
    choice = models.CharField(max_length=5, default=DEFAULT)
    tidy_cards = models.BooleanField(default=TIDY_CARDS_DEFAULT)
    changed_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "%s: %s" % (self.user_id, self.choice)
