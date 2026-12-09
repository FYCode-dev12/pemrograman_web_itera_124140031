from pyramid.response import Response
from pyramid.view import view_config


@view_config(route_name='cors_preflight', request_method='OPTIONS')
def cors_preflight_view(request):
    """Menangani preflight request CORS (OPTIONS) untuk seluruh endpoint /api/*."""
    return Response(status=204)
