from datetime import timedelta

import pytest
from django.utils import timezone
from measurements.forms import MeasurementForm
from measurements.models import Measurement

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "changes,field",
    [
        ({"amount": 0}, "amount"),
        ({"amount": 9999}, "amount"),
        ({"amount": "nan"}, "amount"),
        ({"value_date": "bad"}, "value_date"),
        (
            {"value_date": str(timezone.localdate() + timedelta(days=1))},
            "value_date",
        ),
    ],
)
def test_invalid_form(owner, changes, field):
    data = dict(parameter=1, amount=98, value_date="2026-04-04")
    data.update(changes)
    form = MeasurementForm(data, instance=Measurement(user=owner))
    assert not form.is_valid() and field in form.errors


def test_duplicate_and_edit_instance(owner, own_measurement):
    data = dict(
        parameter=own_measurement.parameter_id,
        amount=99,
        value_date=own_measurement.value_date,
    )
    assert MeasurementForm(data, instance=own_measurement).is_valid()
    form = MeasurementForm(data, instance=Measurement(user=owner))
    assert not form.is_valid() and form.non_field_errors()
    own_measurement.status = Measurement.Status.CANCELLED
    own_measurement.save()
    assert MeasurementForm(data, instance=Measurement(user=owner)).is_valid()
