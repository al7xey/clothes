import pytest
from django.db.models.deletion import ProtectedError
from parameters.models import Parameter

pytestmark = pytest.mark.django_db


def test_parameter_and_generated_width():
    parameter = Parameter.objects.get(pk=1)
    assert str(parameter) == parameter.name
    assert parameter.range_width == parameter.max_value - parameter.min_value
    with pytest.raises(ProtectedError):
        parameter.delete()
