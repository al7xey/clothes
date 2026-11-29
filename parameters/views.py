from django.shortcuts import get_object_or_404, render

from .models import Parameter


def parameters(request):
    return render(request, "parameters/list.html", {
        "parameters": Parameter.objects.all(),
    })


def parameter_detail(request, parameter_id):
    parameter = get_object_or_404(Parameter, pk=parameter_id)
    return render(request, "parameters/detail.html", {"parameter": parameter})
