import os
from dotenv import load_dotenv
from pyramid.config import Configurator
from pyramid.events import NewResponse

load_dotenv()


def add_cors_headers(event):
    """Menambahkan header CORS pada setiap respons agar React frontend dapat mengakses API."""
    allowed_origins = os.environ.get('CORS_ORIGINS', 'http://localhost:5173')
    request_origin = event.request.headers.get('Origin', '')
    origins = [o.strip() for o in allowed_origins.split(',') if o.strip()]

    if '*' in origins:
        origin_header = '*'
    elif request_origin in origins:
        origin_header = request_origin
    else:
        origin_header = origins[0] if origins else 'http://localhost:5173'

    event.response.headers.update(
        {
            'Access-Control-Allow-Origin': origin_header,
            'Access-Control-Allow-Methods': 'GET, POST, PUT, PATCH, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization, X-Requested-With',
            'Access-Control-Max-Age': '3600',
        }
    )


def _is_testing_env(settings):
    """Mendeteksi mode testing agar tidak menimpa koneksi SQLite in-memory dengan .env."""
    if 'dbengine' in settings:
        return True
    url = settings.get('sqlalchemy.url', '')
    return url.startswith('sqlite')


def main(global_config, **settings):
    """Entry point WSGI aplikasi Pyramid."""
    if not _is_testing_env(settings):
        env_url = os.environ.get('DATABASE_URL')
        if env_url:
            settings['sqlalchemy.url'] = env_url

    with Configurator(settings=settings) as config:
        config.include('.models')
        config.include('.routes')
        config.add_subscriber(add_cors_headers, NewResponse)
        config.scan('.views')

    return config.make_wsgi_app()
