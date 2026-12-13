import pytest
from django.db import IntegrityError, transaction
from measurements.models import Measurement

pytestmark = pytest.mark.django_db


def test_status_querysets(owner):
    active = Measurement.objects.create(
        user=owner,
        parameter_id=1,
        amount=98,
        value_date="2026-03-01",
        status="ACTIVE",
    )
    cancelled = Measurement.objects.create(
        user=owner,
        parameter_id=1,
        amount=98,
        value_date="2026-03-02",
        status="CANCELLED",
    )
    completed = Measurement.objects.create(
        user=owner,
        parameter_id=1,
        amount=98,
        value_date="2026-03-03",
        status="COMPLETED",
    )
    values = Measurement.objects.filter(
        pk__in=[active.pk, cancelled.pk, completed.pk]
    )
    assert set(values.active()) == {active, completed}
    assert list(values.cancelled()) == [cancelled]
    assert list(values.completed()) == [completed]
    assert list(values.for_date("2026-03-01")) == [active]


def test_duplicate_constraint_and_cancelled_date(owner, own_measurement):
    data = dict(
        user=owner,
        parameter=own_measurement.parameter,
        amount=98,
        value_date=own_measurement.value_date,
    )
    with pytest.raises(IntegrityError), transaction.atomic():
        Measurement.objects.create(**data)
    own_measurement.status = Measurement.Status.CANCELLED
    own_measurement.save()
    new = Measurement.objects.create(**data)
    assert new.user == owner and new.parameter == own_measurement.parameter
    assert owner.name in str(new)
