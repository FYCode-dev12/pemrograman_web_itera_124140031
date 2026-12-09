def includeme(config):
    """Mendaftarkan seluruh endpoint REST API versi v1 serta handler CORS preflight."""
    # CORS Preflight (OPTIONS) didaftarkan lebih dulu agar menangkap seluruh /api/*
    config.add_route('cors_preflight', '/api/{subpath:.*}', request_method='OPTIONS')

    # Health check
    config.add_route('health', '/api/v1/health')

    # Categories CRUD
    config.add_route('categories', '/api/v1/categories')
    config.add_route('category_detail', '/api/v1/categories/{id}')

    # Products CRUD
    config.add_route('products', '/api/v1/products')
    config.add_route('product_detail', '/api/v1/products/{id}')
