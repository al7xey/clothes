from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from models.items import get_fit_status
from .forms import ItemForm
from .models import Item


def items(request):
    return render(request, "items/list.html", {
        "items": Item.objects.select_related("user"),
    })


def item_detail(request, item_id):
    item = get_object_or_404(Item.objects.select_related("user"), pk=item_id)
    suitable = item.fit_status()
    return render(request, "items/detail.html", {
        "item": item, "suitable": suitable,
        "fit_status": get_fit_status(suitable),
    })


def item_by_slug(request, slug):
    item = get_object_or_404(Item.objects.select_related("user"), slug=slug)
    return item_detail(request, item.pk)


@require_http_methods(["GET", "POST"])
def item_create(request):
    form = ItemForm(request.POST if request.method == "POST" else None,
                    request.FILES if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        messages.success(request, "Вещь добавлена.")
        return redirect(item)
    return render(request, "items/form.html", {
        "form": form, "title": "Добавить вещь",
    })


@require_http_methods(["GET", "POST"])
def item_edit(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    form = ItemForm(request.POST if request.method == "POST" else None,
                    request.FILES if request.method == "POST" else None,
                    instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Изменения сохранены.")
        return redirect(item)
    return render(request, "items/form.html", {
        "form": form, "title": "Редактировать вещь", "item": item,
    })
