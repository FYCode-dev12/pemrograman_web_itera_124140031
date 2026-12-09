import os
from setuptools import setup, find_packages

here = os.path.abspath(os.path.dirname(__file__))

requires = [
    'alembic>=1.13.0',
    'marshmallow>=3.19.0,<4.0.0',
    'plaster_pastedeploy>=1.0.1',
    'psycopg2-binary>=2.9.10',
    'pyramid>=2.0.2',
    'pyramid_debugtoolbar>=4.12',
    'pyramid_jinja2>=2.10',
    'pyramid_retry>=2.1.1',
    'pyramid_tm>=2.6',
    'python-dotenv>=1.0.0',
    'SQLAlchemy>=2.0.31,<2.1',
    'transaction>=4.0',
    'waitress>=3.0.0',
    'zope.sqlalchemy>=3.1',
]

tests_require = [
    'pytest>=7.4.0',
    'webtest>=3.0.0',
]

setup(
    name='ecommerce_api',
    version='0.1.0',
    description='E-Commerce Categories & Products RESTful API using Pyramid, SQLAlchemy, Alembic & Marshmallow',
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Pyramid',
        'Topic :: Internet :: WWW/HTTP',
        'Topic :: Internet :: WWW/HTTP :: WSGI :: Application',
    ],
    author='Febrian Yoel Anggara Saputra',
    author_email='febrian.124140031@student.itera.ac.id',
    url='',
    keywords='web pyramid sqlalchemy marshmallow alembic rest api',
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    extras_require={
        'testing': tests_require,
    },
    install_requires=requires,
    entry_points={
        'paste.app_factory': [
            'main = ecommerce_api:main',
        ],
        'console_scripts': [
            'initialize_ecommerce_db = ecommerce_api.scripts.initialize_db:main',
        ],
    },
)
