from django import forms

from .models import Item


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ("name", "size", "image")
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={"accept": "image/png,image/jpeg,image/webp"}
            )
        }
        help_texts = {"image": "PNG, JPEG или WebP, не больше 5 МБ."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError(
                "Введите название хотя бы из двух букв."
            )
        return name

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and hasattr(image, "image"):
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Размер файла не должен превышать 5 МБ."
                )
            if image.image.format not in ("PNG", "JPEG", "WEBP"):
                raise forms.ValidationError("Выберите PNG, JPEG или WebP.")
        return image
