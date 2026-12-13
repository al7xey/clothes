from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from sizesystem.mixins import DataMixin
from .forms import ProfileForm, RegistrationForm


class RegisterView(DataMixin, CreateView):
    form_class = RegistrationForm
    template_name = "users/form.html"
    title_page = "Регистрация"
    success_url = reverse_lazy("users:register_done")


class ProfileView(LoginRequiredMixin, DataMixin, TemplateView):
    template_name = "users/profile.html"
    title_page = "Профиль"


class ProfileUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    form_class = ProfileForm
    template_name = "users/form.html"
    title_page = "Изменить профиль"
    success_url = reverse_lazy("users:profile")

    def get_object(self, queryset=None):
        return self.request.user
