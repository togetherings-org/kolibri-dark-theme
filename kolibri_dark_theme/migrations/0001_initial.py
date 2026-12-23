from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="ThemeChoice",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("user_id", models.CharField(max_length=32, unique=True)),
                ("choice", models.CharField(default="auto", max_length=5)),
                ("changed_at", models.DateTimeField(auto_now=True)),
            ],
        ),
    ]
