from pyramid.view import view_config


@view_config(route_name='health', request_method='GET', renderer='json')
def health_view(request):
    """Endpoint pengecekan status layanan API."""
    return {
        'status': 'ok',
        'service': 'ecommerce-api',
        'version': 'v1',
    }
