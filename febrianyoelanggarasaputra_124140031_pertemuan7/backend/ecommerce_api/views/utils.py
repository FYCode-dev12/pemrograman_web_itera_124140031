import json


def parse_json_body(request):
    """Mengurai payload JSON dari body request dan memvalidasi tipe objek dict."""
    try:
        payload = request.json_body
    except (ValueError, json.JSONDecodeError):
        return None, 'Payload JSON tidak valid.'

    if not isinstance(payload, dict):
        return None, 'Payload harus berupa objek JSON.'

    return payload, None


def parse_int_param(raw_value, field_name='id'):
    """Mengonversi parameter path atau query menjadi integer positif."""
    try:
        value = int(raw_value)
        if value < 1:
            raise ValueError()
        return value, None
    except (TypeError, ValueError):
        return None, f'Parameter {field_name} harus berupa bilangan bulat positif.'


def success_response(request, data, status=200, message=None, meta=None):
    """Membentuk payload respons JSON standar untuk operasi yang berhasil."""
    request.response.status = status
    body = {'status': 'success', 'data': data}
    if message:
        body['message'] = message
    if meta is not None:
        body['meta'] = meta
    return body


def error_response(request, status, message, errors=None):
    """Membentuk payload respons JSON standar untuk error validasi atau bisnis."""
    request.response.status = status
    body = {'status': 'error', 'message': message}
    if errors is not None:
        body['errors'] = errors
    return body
