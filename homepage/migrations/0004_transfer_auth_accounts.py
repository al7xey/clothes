from datetime import timezone as datetime_timezone

from django.db import migrations
from django.utils import timezone


def transfer_accounts(apps, schema_editor):
    connection = schema_editor.connection
    tables = connection.introspection.table_names()
    if "auth_user" not in tables:
        return
    User = apps.get_model("homepage", "User")
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, username, email, password, first_name, "
                       "last_name, is_active, is_staff, is_superuser, "
                       "last_login, date_joined FROM auth_user")
        rows = cursor.fetchall()
        mapping = {}
        for row in rows:
            (old_id, username, email, password, first, last, active,
             staff, superuser, login, joined) = row
            email = email or f"legacy-auth-{old_id}@example.invalid"
            user = User.objects.filter(email__iexact=email).first()
            if user is None:
                user = User(email=email, name=(first + " " + last).strip()
                            or username)
            if User.objects.filter(username=username).exclude(pk=user.pk).exists():
                username = f"auth-{old_id}-{username}"[:150]
            user.username, user.password = username, password
            user.first_name, user.last_name = first, last
            user.is_active, user.is_staff = active, staff
            user.is_superuser = superuser
            if login and timezone.is_naive(login):
                login = timezone.make_aware(login, datetime_timezone.utc)
            if timezone.is_naive(joined):
                joined = timezone.make_aware(joined, datetime_timezone.utc)
            user.last_login, user.date_joined = login, joined
            user.save()
            mapping[old_id] = user.pk
            for table, field, relation in [
                ("auth_user_groups", "group_id", user.groups),
                ("auth_user_user_permissions", "permission_id",
                 user.user_permissions),
            ]:
                if table in tables:
                    cursor.execute(f"SELECT {field} FROM {table} WHERE user_id = %s",
                                   [old_id])
                    relation.add(*(value[0] for value in cursor.fetchall()))
        # One CASE prevents collisions when old and new primary keys overlap.
        if mapping and "django_admin_log" in tables:
            cases = " ".join("WHEN %s THEN %s" for _ in mapping)
            params = [value for pair in mapping.items() for value in pair]
            cursor.execute("UPDATE django_admin_log SET user_id = CASE user_id "
                           + cases + " ELSE user_id END", params)
    if "django_admin_log" in tables:
        LogEntry = apps.get_model("admin", "LogEntry")
        new_field = LogEntry._meta.get_field("user")
        old_field = new_field.clone()
        old_field.set_attributes_from_name("user")
        old_field.model = LogEntry
        old_field.remote_field.model = apps.get_model("auth", "User")
        schema_editor.alter_field(LogEntry, old_field, new_field)


class Migration(migrations.Migration):
    dependencies = [
        ("homepage", "0003_alter_user_username"),
        ("admin", "0003_logentry_add_action_flag_choices"),
    ]
    operations = [migrations.RunPython(transfer_accounts,
                                      migrations.RunPython.noop)]
