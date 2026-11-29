from django.shortcuts import get_object_or_404, render

from models.items import get_fit_status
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
