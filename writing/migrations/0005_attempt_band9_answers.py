from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("writing", "0004_skillattempt_fulltest"),
    ]

    operations = [
        migrations.AddField(
            model_name="attempt",
            name="band9_answers",
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
