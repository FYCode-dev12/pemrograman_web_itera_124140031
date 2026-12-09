from decimal import Decimal
import pytest
from sqlalchemy.exc import IntegrityError

from ecommerce_api.models import Category, Product


def test_category_product_relationship(dbsession):
    """Memastikan relasi One-to-Many antara Category dan Product berjalan dua arah."""
    category = Category(
        name='Audio & Musik',
        slug='audio-musik',
        description='Headphone dan speaker.',
    )
    dbsession.add(category)
    dbsession.flush()

    product = Product(
        category_id=category.id,
        name='Headphone Studio M50x',
        sku='AUD-M50X-01',
        price=Decimal('2250000.00'),
        stock=8,
    )
    dbsession.add(product)
    dbsession.flush()

    assert category.id is not None
    assert product.id is not None
    assert product.is_active is True
    assert product.category.name == 'Audio & Musik'
    assert len(category.products) == 1
    assert category.products[0].sku == 'AUD-M50X-01'


def test_product_requires_valid_category_foreign_key(dbsession):
    """Memastikan constraint ForeignKey menolak produk dengan category_id tidak valid."""
    orphan_product = Product(
        category_id=9999,
        name='Produk Tanpa Kategori',
        sku='ORPHAN-01',
        price=Decimal('10000.00'),
        stock=1,
    )
    dbsession.add(orphan_product)
    with pytest.raises(IntegrityError):
        dbsession.flush()
