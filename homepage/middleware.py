from django.http import Http404
from django.utils.deprecation import MiddlewareMixin

from .views import page_not_found


class Custom404Middleware(MiddlewareMixin):
    def process_exception(self, request, exception):
        # Пользователь видит одну страницу 404 и с включённой отладкой.
        if isinstance(exception, Http404):
            return page_not_found(request, exception)
        return None
