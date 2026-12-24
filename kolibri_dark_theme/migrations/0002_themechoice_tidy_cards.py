from django.db import migrations, models


class Migration(migrations.Migration):
    """Tidy channel cards are on for everyone, also for people who already chose a theme."""

    dependencies = [("kolibri_dark_theme", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="themechoice",
            name="tidy_cards",
            field=models.BooleanField(default=True),
        ),
    ]
