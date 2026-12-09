import argparse
from decimal import Decimal
import sys

from pyramid.paster import bootstrap, setup_logging
from sqlalchemy.exc import OperationalError

from ..models import Category, Product


SEED_CATEGORIES = [
    {
        'name': 'Elektronik & Komputer',
        'slug': 'elektronik-komputer',
        'description': 'Perangkat keras komputer, monitor, keyboard mekanikal, dan aksesori produktivitas.',
    },
    {
        'name': 'Fashion & Lifestyle',
        'slug': 'fashion-lifestyle',
        'description': 'Tas harian, jam tangan, dan perlengkapan gaya hidup modern.',
    },
    {
        'name': 'Peralatan Rumah Tangga',
        'slug': 'peralatan-rumah-tangga',
        'description': 'Peralatan dapur minimalis, lampu meja pintar, dan perlengkapan ruang kerja.',
    },
    {
        'name': 'Buku & Alat Tulis',
        'slug': 'buku-alat-tulis',
        'description': 'Buku referensi teknologi, jurnal catatan, dan perlengkapan menulis.',
    },
]

SEED_PRODUCTS = [
    {
        'category_slug': 'elektronik-komputer',
        'name': 'Keyboard Mekanikal Keychron K2 Pro',
        'sku': 'ELK-K2PRO-001',
        'description': 'Keyboard wireless hot-swappable dengan layout 75% dan dukungan QMK/VIA.',
        'price': Decimal('1450000.00'),
        'stock': 18,
    },
    {
        'category_slug': 'elektronik-komputer',
        'name': 'Mouse Ergonomis Logitech MX Master 3S',
        'sku': 'ELK-MX3S-002',
        'description': 'Mouse produktivitas dengan sensor 8000 DPI dan roda gulir MagSpeed senyap.',
        'price': Decimal('1625000.00'),
        'stock': 12,
    },
    {
        'category_slug': 'elektronik-komputer',
        'name': 'Monitor USB-C Dell UltraSharp 27"',
        'sku': 'ELK-U2723QE-003',
        'description': 'Monitor 4K IPS dengan hub USB-C Power Delivery 90W untuk ruang kerja ringkas.',
        'price': Decimal('7850000.00'),
        'stock': 6,
    },
    {
        'category_slug': 'fashion-lifestyle',
        'name': 'Ransel Laptop Minimalis 20L',
        'sku': 'FSH-BAG20L-001',
        'description': 'Tas punggung tahan cipratan air dengan kompartemen empuk untuk laptop 16 inci.',
        'price': Decimal('549000.00'),
        'stock': 25,
    },
    {
        'category_slug': 'peralatan-rumah-tangga',
        'name': 'Lampu Meja LED ScreenBar Pro',
        'sku': 'RMH-SBAR-001',
        'description': 'Lampu monitor asimetris bebas pantulan layar dengan pengaturan suhu warna otomatis.',
        'price': Decimal('695000.00'),
        'stock': 14,
    },
    {
        'category_slug': 'buku-alat-tulis',
        'name': 'Designing Data-Intensive Applications',
        'sku': 'BKU-DDIA-001',
        'description': 'Buku panduan arsitektur sistem terdistribusi, basis data, dan keandalan aplikasi.',
        'price': Decimal('620000.00'),
        'stock': 20,
    },
]


def setup_models(dbsession):
    """Menambahkan data awal kategori dan produk secara idempoten."""
    category_map = {}

    for cat_data in SEED_CATEGORIES:
        category = (
            dbsession.query(Category)
            .filter(Category.slug == cat_data['slug'])
            .first()
        )
        if not category:
            category = Category(**cat_data)
            dbsession.add(category)
            dbsession.flush()
        category_map[category.slug] = category

    for prod_data in SEED_PRODUCTS:
        product = (
            dbsession.query(Product)
            .filter(Product.sku == prod_data['sku'])
            .first()
        )
        if not product:
            category = category_map[prod_data['category_slug']]
            product = Product(
                category_id=category.id,
                name=prod_data['name'],
                sku=prod_data['sku'],
                description=prod_data['description'],
                price=prod_data['price'],
                stock=prod_data['stock'],
            )
            dbsession.add(product)

    dbsession.flush()


def parse_args(argv):
    parser = argparse.ArgumentParser(description='Seed data awal e-commerce')
    parser.add_argument(
        'config_uri',
        help='Path file konfigurasi INI, contoh: development.ini',
    )
    return parser.parse_args(argv[1:])


def main(argv=sys.argv):
    args = parse_args(argv)
    setup_logging(args.config_uri)
    env = bootstrap(args.config_uri)

    try:
        with env['request'].tm:
            dbsession = env['request'].dbsession
            setup_models(dbsession)
        print('Data awal Category & Product berhasil disiapkan.')
    except OperationalError as exc:
        print(
            'Gagal terhubung ke database. Pastikan PostgreSQL aktif dan migrasi '
            f'Alembic sudah dijalankan.\nDetail: {exc}'
        )
        sys.exit(1)
    finally:
        env['closer']()
