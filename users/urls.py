from django.contrib.auth import views as auth
from django.urls import path, reverse_lazy
from django.views.generic import TemplateView

from .views import ProfileUpdateView, ProfileView, RegisterView

app_name = "users"
form_template = "users/form.html"
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path(
        "register/done/",
        TemplateView.as_view(
            template_name="users/done.html",
            extra_context={"title": "Регистрация завершена"},
        ),
        name="register_done",
    ),
    path(
        "login/",
        auth.LoginView.as_view(
            template_name=form_template, extra_context={"title": "Вход"}
        ),
        name="login",
    ),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("profile/edit/", ProfileUpdateView.as_view(), name="profile_edit"),
    path(
        "password/change/",
        auth.PasswordChangeView.as_view(
            template_name=form_template,
            extra_context={"title": "Смена пароля"},
            success_url=reverse_lazy("users:password_change_done"),
        ),
        name="password_change",
    ),
    path(
        "password/change/done/",
        auth.PasswordChangeDoneView.as_view(
            template_name="users/done.html",
            extra_context={"title": "Пароль изменён"},
        ),
        name="password_change_done",
    ),
    path(
        "password/reset/",
        auth.PasswordResetView.as_view(
            template_name=form_template,
            extra_context={"title": "Восстановление пароля"},
            email_template_name="users/reset_email.txt",
            subject_template_name="users/reset_subject.txt",
            success_url=reverse_lazy("users:password_reset_done"),
        ),
        name="password_reset",
    ),
    path(
        "password/reset/done/",
        auth.PasswordResetDoneView.as_view(
            template_name="users/done.html",
            extra_context={"title": "Проверьте почту"},
        ),
        name="password_reset_done",
    ),
    path(
        "password/reset/<uidb64>/<token>/",
        auth.PasswordResetConfirmView.as_view(
            template_name="users/reset_confirm.html",
            success_url=reverse_lazy("users:password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    path(
        "password/reset/complete/",
        auth.PasswordResetCompleteView.as_view(
            template_name="users/done.html",
            extra_context={"title": "Новый пароль сохранён"},
        ),
        name="password_reset_complete",
    ),
]
