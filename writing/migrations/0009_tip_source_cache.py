from django.db import migrations, models


def restrict_cache(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("ALTER TABLE writing_tipsourcecache ENABLE ROW LEVEL SECURITY")
        cursor.execute("REVOKE ALL ON TABLE writing_tipsourcecache FROM PUBLIC")
        cursor.execute("SELECT rolname FROM pg_roles WHERE rolname IN ('anon', 'authenticated')")
        for (role,) in cursor.fetchall():
            cursor.execute("REVOKE ALL ON TABLE writing_tipsourcecache FROM " +
                           schema_editor.quote_name(role))


class Migration(migrations.Migration):
    dependencies = [("writing", "0008_speaking_session_identity")]
    operations = [
        migrations.CreateModel(
            name="TipSourceCache",
            fields=[
                ("key", models.CharField(max_length=96, primary_key=True, serialize=False)),
                ("payload", models.JSONField(default=dict)),
                ("fetched_at", models.DateTimeField(blank=True, null=True)),
                ("next_fetch_at", models.DateTimeField(blank=True, null=True)),
            ],
            options={"verbose_name": "Source tips cache entry"},
        ),
        migrations.RunPython(restrict_cache, migrations.RunPython.noop),
    ]
