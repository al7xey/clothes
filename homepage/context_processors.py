from datetime import date


def project_info(request):
    return {"project_name": "Система учета размеров одежды",
            "current_year": date.today().year}
