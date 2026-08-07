from rest_framework.response import Response


def success_response(
    data=None,
    detail=None,
    status_code=200,
):
    response_data = {
        "success": True,
        "status_code": status_code,
    }

    if detail is not None:
        response_data["detail"] = detail

    if data is not None:
        response_data["data"] = data

    return Response(
        response_data,
        status=status_code,
    )


def error_response(code, detail, status_code, errors=None):
    response_data = {
        "success": False,
        "status_code": status_code,
        "code": code,
        "detail": detail,
    }

    if errors:
        response_data["errors"] = errors

    return response_data
