def access_info(request):
    return {
        "can_review_measurements": request.user.has_perm(
            "measurements.review_measurement"
        )
    }
