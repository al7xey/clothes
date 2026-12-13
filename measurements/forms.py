from django import forms
from django.core.exceptions import ValidationError

from parameters.models import Parameter
from .models import Measurement

SORT_CHOICES = [
    ("date", "Новые сначала"),
    ("oldest", "Старые сначала"),
    ("parameter", "По параметру"),
    ("amount", "По значению"),
]


class MeasurementFilterForm(forms.Form):
    q = forms.CharField(label="Поиск", required=False, max_length=150)
    date = forms.DateField(
        label="Дата",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
    parameter = forms.ModelChoiceField(
        label="Параметр",
        queryset=Parameter.objects.all(),
        required=False,
        empty_label="Все параметры",
    )
    sort = forms.ChoiceField(
        label="Порядок",
        choices=SORT_CHOICES,
        required=False,
        initial="date",
    )
    status = forms.ChoiceField(
        label="Статус",
        required=False,
        choices=[("", "Без отменённых"), ("all", "Вся история")]
        + list(Measurement.Status.choices),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class MeasurementForm(forms.ModelForm):
    class Meta:
        model = Measurement
        fields = ("parameter", "amount", "value_date")
        widgets = {
            "value_date": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d"
            ),
            "amount": forms.NumberInput(attrs={"step": "0.1"}),
        }
        help_texts = {
            "amount": "Введите мерку в единицах выбранного параметра.",
            "value_date": "Сегодня или более ранняя дата.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean(self):
        data = super().clean()
        user = self.instance.user if self.instance.user_id else None
        parameter = data.get("parameter")
        selected_date = data.get("value_date")
        if (
            user
            and parameter
            and selected_date
            and self.instance.status != Measurement.Status.CANCELLED
        ):
            # При редактировании запись не должна конфликтовать сама с собой.
            duplicates = (
                Measurement.objects.active()
                .filter(
                    user=user,
                    parameter=parameter,
                    value_date=selected_date,
                )
                .exclude(pk=self.instance.pk)
            )
            if duplicates.exists():
                raise ValidationError(
                    "На эту дату уже есть мерка пользователя "
                    "по этому параметру. "
                    "Измените существующую запись или отмените её."
                )
        return data
