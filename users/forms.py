from django import forms
from django.contrib.auth.forms import UserCreationForm

from homepage.models import User


class EmailMixin:
    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        users = User.objects.filter(email__iexact=email)
        if self.instance.pk:
            users = users.exclude(pk=self.instance.pk)
        if users.exists():
            raise forms.ValidationError("Эта почта уже используется.")
        return email

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Введите имя не короче двух букв.")
        return name


class RegistrationForm(EmailMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "name", "email")

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Этот логин уже занят.")
        return username


class ProfileForm(EmailMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "email")
