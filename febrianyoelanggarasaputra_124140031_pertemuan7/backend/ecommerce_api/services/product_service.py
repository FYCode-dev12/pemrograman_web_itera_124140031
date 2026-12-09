from sqlalchemy import or_
from sqlalchemy.orm import joinedload

from ..models import Category, Product
from .exceptions import ConflictError, NotFoundError


class ProductService:
    """Service layer untuk mengelola logika bisnis dan relasi entitas Product."""

    @staticmethod
    def _ensure_active_category(dbsession, category_id):
        category = (
            dbsession.query(Category)
            .filter(
                Category.id == category_id,
                Category.is_active == True,  # noqa: E712
            )
            .first()
        )
        if not category:
            raise NotFoundError(
                'Kategori tujuan tidak ditemukan atau tidak aktif.',
                errors={'category_id': ['Kategori tidak ditemukan.']},
            )
        return category

    @staticmethod
    def get_all(dbsession, category_id=None, search=None):
        query = (
            dbsession.query(Product)
            .options(joinedload(Product.category))
            .filter(Product.is_active == True)  # noqa: E712
        )
        if category_id is not None:
            query = query.filter(Product.category_id == category_id)
        if search:
            pattern = f'%{search.strip()}%'
            query = query.filter(
                or_(
                    Product.name.ilike(pattern),
                    Product.sku.ilike(pattern),
                )
            )
        return query.order_by(Product.id.desc()).all()

    @staticmethod
    def get_by_id(dbsession, product_id):
        return (
            dbsession.query(Product)
            .options(joinedload(Product.category))
            .filter(
                Product.id == product_id,
                Product.is_active == True,  # noqa: E712
            )
            .first()
        )

    @staticmethod
    def create(dbsession, data):
        ProductService._ensure_active_category(dbsession, data['category_id'])

        existing_sku = (
            dbsession.query(Product)
            .filter(Product.sku.ilike(data['sku']))
            .first()
        )
        if existing_sku:
            raise ConflictError(
                'SKU produk sudah terdaftar.',
                errors={'sku': ['SKU sudah digunakan oleh produk lain.']},
            )

        product = Product(**data)
        dbsession.add(product)
        dbsession.flush()
        dbsession.refresh(product)
        return ProductService.get_by_id(dbsession, product.id)

    @staticmethod
    def update(dbsession, product_id, data):
        product = ProductService.get_by_id(dbsession, product_id)
        if not product:
            raise NotFoundError('Produk tidak ditemukan.')

        if 'category_id' in data:
            ProductService._ensure_active_category(dbsession, data['category_id'])

        if 'sku' in data:
            existing_sku = (
                dbsession.query(Product)
                .filter(
                    Product.sku.ilike(data['sku']),
                    Product.id != product_id,
                )
                .first()
            )
            if existing_sku:
                raise ConflictError(
                    'SKU produk sudah terdaftar.',
                    errors={'sku': ['SKU sudah digunakan oleh produk lain.']},
                )

        for key, value in data.items():
            setattr(product, key, value)

        dbsession.flush()
        dbsession.refresh(product)
        return ProductService.get_by_id(dbsession, product.id)

    @staticmethod
    def delete(dbsession, product_id):
        product = ProductService.get_by_id(dbsession, product_id)
        if not product:
            raise NotFoundError('Produk tidak ditemukan.')

        product.is_active = False
        dbsession.flush()
        return True
