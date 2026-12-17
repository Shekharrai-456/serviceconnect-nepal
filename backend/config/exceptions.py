"""Custom exception handler providing a consistent API error format."""
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF errors in a uniform {error: {code, message, details}} envelope."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    data = response.data
    if isinstance(data, dict) and "detail" in data:
        message = str(data["detail"])
        details = {k: v for k, v in data.items() if k != "detail"}
    elif isinstance(data, list):
        message = str(data[0]) if data else "Request failed."
        details = {"non_field_errors": data}
    else:
        message = "Validation failed."
        details = data

    response.data = {
        "error": {
            "code": response.status_code,
            "message": message,
            "details": details or {},
        }
    }
    return response
