"""Отдельная тестовая база с исходными данными ПР7."""

import pytest
from django.core.management import call_command


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        call_command("import_pr7", verbosity=0)


@pytest.fixture(autouse=True)
def database_for_web_tests(request):
    if request.module.__name__.endswith("test_web"):
        request.getfixturevalue("db")


@pytest.fixture
def client(db):
    from django.test import Client
    from homepage.models import User

    result = Client()
    result.force_login(User.objects.get(pk=1))
    return result
