import re

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core import mail
from django.core.management import call_command
from django.test import Client
from django.urls import reverse

from measurements.models import Measurement

pytestmark = pytest.mark.django_db
PASSWORD = "Strong-test-pass-937!"


@pytest.fixture
def account():
    return get_user_model().objects.create_user(
        username="student",
        name="Студент",
        email="student@example.org",
        password=PASSWORD,
    )


@pytest.fixture
def guest():
    return Client()


def test_registration_hash_and_success_page(guest):
    response = guest.post(
        reverse("users:register"),
        {
            "username": "newuser",
            "name": "Новый пользователь",
            "email": "new@example.org",
            "password1": PASSWORD,
            "password2": PASSWORD,
        },
    )
    assert response.url == reverse("users:register_done")
    user = get_user_model().objects.get(username="newuser")
    assert user.password != PASSWORD and user.check_password(PASSWORD)
    assert guest.get(response.url).status_code == 200


@pytest.mark.parametrize(
    "changes,field",
    [
        ({"username": "student"}, "username"),
        ({"email": "STUDENT@example.org"}, "email"),
        ({"name": "a"}, "name"),
        ({"password2": "wrong"}, "password2"),
        ({"password1": "123", "password2": "123"}, "password2"),
    ],
)
def test_registration_errors(guest, account, changes, field):
    data = {
        "username": "new",
        "name": "Студент",
        "email": "new@ex.org",
        "password1": PASSWORD,
        "password2": PASSWORD,
    }
    data.update(changes)
    response = guest.post(reverse("users:register"), data)
    assert field in response.context["form"].errors
    assert not get_user_model().objects.filter(username="new").exists()


def test_login_logout_and_external_next(guest, account):
    response = guest.post(
        reverse("users:login") + "?next=https://example.com",
        {"username": account.username, "password": PASSWORD},
    )
    assert response.url == reverse("measurements:list")
    assert guest.get(reverse("users:profile")).status_code == 200
    assert guest.get(reverse("users:logout")).status_code == 405
    assert guest.post(reverse("users:logout")).status_code == 302
    assert guest.get(reverse("users:profile")).status_code == 302


def test_wrong_password_and_inactive_user(guest, account):
    url = reverse("users:login")
    assert (
        guest.post(url, {"username": "student", "password": "wrong"})
        .context["form"]
        .errors
    )
    account.is_active = False
    account.save()
    assert (
        guest.post(url, {"username": "student", "password": PASSWORD})
        .context["form"]
        .errors
    )


def test_profile_only_edits_allowed_fields(guest, account):
    guest.force_login(account)
    guest.post(
        reverse("users:profile_edit"),
        {
            "name": "Новое имя",
            "email": "changed@ex.org",
            "username": "hacked",
            "is_superuser": True,
            "id": 1,
        },
    )
    account.refresh_from_db()
    assert account.name == "Новое имя" and account.email == "changed@ex.org"
    assert account.username == "student" and not account.is_superuser
    assert get_user_model().objects.get(pk=1).name == "Алексей Семенов"


def test_password_change_keeps_session(guest, account):
    guest.force_login(account)
    response = guest.post(
        reverse("users:password_change"),
        {
            "old_password": PASSWORD,
            "new_password1": PASSWORD + "2",
            "new_password2": PASSWORD + "2",
        },
    )
    assert response.status_code == 302
    account.refresh_from_db()
    assert account.check_password(PASSWORD + "2")
    assert guest.get(reverse("users:profile")).status_code == 200


def test_reset_mail_token_and_reuse(guest, account, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    response = guest.post(
        reverse("users:password_reset"), {"email": account.email}
    )
    assert response.status_code == 302
    assert len(mail.outbox) == 1
    link = re.search(r"http[^\s]+", mail.outbox[0].body).group()
    path = link.split("testserver", 1)[1]
    response = guest.get(path)
    assert response.status_code == 302
    response = guest.post(
        response.url,
        {"new_password1": PASSWORD + "3", "new_password2": PASSWORD + "3"},
    )
    assert response.url == reverse("users:password_reset_complete")
    account.refresh_from_db()
    assert account.check_password(PASSWORD + "3")
    assert not guest.get(path).context["validlink"]


def test_unknown_email_does_not_disclose_account(guest, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    response = guest.post(
        reverse("users:password_reset"), {"email": "unknown@example.org"}
    )
    assert response.url == reverse("users:password_reset_done")
    assert not mail.outbox


@pytest.mark.parametrize(
    "url",
    [
        "/measurements/",
        "/measurements/create/",
        "/measurements/1/",
        "/measurements/1/edit/",
        "/items/",
        "/statistics/",
        "/users/profile/",
    ],
)
def test_guest_is_redirected_to_login(guest, url):
    response = guest.get(url)
    assert response.status_code == 302
    assert response.url.startswith(reverse("users:login") + "?next=")


@pytest.mark.parametrize(
    "method,url",
    [
        ("get", "/measurements/3/"),
        ("get", "/measurements/3/edit/"),
        ("post", "/measurements/3/edit/"),
        ("post", "/measurements/3/cancel/"),
        ("get", "/items/2/"),
        ("post", "/items/2/edit/"),
    ],
)
def test_other_users_objects_are_404(client, method, url):
    before = Measurement.objects.get(pk=3).status
    assert getattr(client, method)(url).status_code == 404
    assert Measurement.objects.get(pk=3).status == before


def test_owner_is_assigned_by_server(client):
    client.post(
        reverse("measurements:create"),
        {"user": 2, "parameter": 1, "amount": 99, "value_date": "2026-01-03"},
    )
    value = Measurement.objects.get(value_date="2026-01-03")
    assert value.user_id == 1
    response = client.get(reverse("measurements:list"), {"user": 2})
    assert all(v.user_id == 1 for v in response.context["values"])
    assert "user" not in response.context["form"].fields


def test_cancel_get_does_not_change_data(client):
    assert client.get("/measurements/1/cancel/").status_code == 405
    assert Measurement.objects.get(pk=1).status == "ACTIVE"


def test_groups_and_individual_permission(client, account):
    call_command("setup_user_groups")
    client.force_login(account)
    url = reverse("measurements:review")
    assert client.get(url).status_code == 403
    account.groups.add(Group.objects.get(name="Проверяющие мерки"))
    assert client.get(url).status_code == 200
    assert "Проверка мерок" in client.get("/").content.decode()
    account.groups.clear()
    permission = Permission.objects.get(codename="review_measurement")
    account.user_permissions.add(permission)
    assert client.get(url).status_code == 200
    account.user_permissions.remove(permission)
    assert client.get(url).status_code == 403


@pytest.mark.parametrize(
    "url", ["/users/register/", "/users/login/", "/users/password/reset/"]
)
def test_account_forms_have_csrf(url):
    strict = Client(enforce_csrf_checks=True)
    assert strict.post(url, {}).status_code == 403


def test_reset_writes_real_file(guest, account, settings, tmp_path):
    settings.EMAIL_BACKEND = "django.core.mail.backends.filebased.EmailBackend"
    settings.EMAIL_FILE_PATH = tmp_path
    guest.post(reverse("users:password_reset"), {"email": account.email})
    files = list(tmp_path.iterdir())
    assert len(files) == 1
    message = files[0].read_text(encoding="utf-8")
    assert account.email in message
    assert "/users/password/reset/" in message


def test_bad_reset_token(guest):
    response = guest.get(
        reverse("users:password_reset_confirm", args=["MQ", "invalid-token"])
    )
    assert response.status_code == 200 and not response.context["validlink"]


def test_profile_rejects_other_accounts_email(guest, account, owner):
    guest.force_login(account)
    response = guest.post(
        reverse("users:profile_edit"),
        {"name": "Новое имя", "email": owner.email.upper()},
    )
    assert "email" in response.context["form"].errors
    account.refresh_from_db()
    assert account.email == "student@example.org"


def test_wrong_old_password_does_not_change_password(guest, account):
    guest.force_login(account)
    response = guest.post(
        reverse("users:password_change"),
        {
            "old_password": "wrong",
            "new_password1": PASSWORD + "4",
            "new_password2": PASSWORD + "4",
        },
    )
    assert "old_password" in response.context["form"].errors
    account.refresh_from_db()
    assert account.check_password(PASSWORD)
