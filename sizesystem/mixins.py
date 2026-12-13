class DataMixin:
    title_page = "Учёт размеров одежды"
    paginate_by = 5
    extra_context = None

    def get_mixin_context(self, context, **kwargs):
        context.update(self.extra_context or {})
        context.update(kwargs)
        context["title"] = self.title_page
        return context

    def get_context_data(self, **kwargs):
        return self.get_mixin_context(super().get_context_data(**kwargs))
