import re
from sqlalchemy import or_
from sqlalchemy.orm import joinedload

from ..models import Category, Product
from .exceptions import ConflictError, NotFoundError


def _slugify(value):
    slug = re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')
    return slug or 'kategori'


class CategoryService:
    """Service layer untuk mengelola logika bisnis entitas Category."""

    @staticmethod
    def get_all(dbsession, search=None):
        query = (
            dbsession.query(Category)
            .options(joinedload(Category.products))
            .filter(Category.is_active == True)  # noqa: E712
        )
        if search:
            pattern = f'%{search.strip()}%'
            query = query.filter(
                or_(
                    Category.name.ilike(pattern),
                    Category.slug.ilike(pattern),
                )
            )
        return query.order_by(Category.id.asc()).all()

    @staticmethod
    def get_by_id(dbsession, category_id):
        return (
            dbsession.query(Category)
            .options(joinedload(Category.products))
            .filter(
                Category.id == category_id,
                Category.is_active == True,  # noqa: E712
            )
            .first()
        )

    @staticmethod
    def create(dbsession, data):
        name = data['name']
        slug = data.get('slug') or _slugify(name)

        existing_name = (
            dbsession.query(Category)
            .filter(Category.name.ilike(name))
            .first()
        )
        if existing_name:
            raise ConflictError(
                'Nama kategori sudah digunakan.',
                errors={'name': ['Nama kategori sudah terdaftar.']},
            )

        existing_slug = (
            dbsession.query(Category)
            .filter(Category.slug == slug)
            .first()
        )
        if existing_slug:
            raise ConflictError(
                'Slug kategori sudah digunakan.',
                errors={'slug': ['Slug kategori sudah terdaftar.']},
            )

        category = Category(
            name=name,
            slug=slug,
            description=data.get('description'),
        )
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def update(dbsession, category_id, data):
        category = CategoryService.get_by_id(dbsession, category_id)
        if not category:
            raise NotFoundError('Kategori tidak ditemukan.')

        if 'name' in data:
            existing_name = (
                dbsession.query(Category)
                .filter(
                    Category.name.ilike(data['name']),
                    Category.id != category_id,
                )
                .first()
            )
            if existing_name:
                raise ConflictError(
                    'Nama kategori sudah digunakan.',
                    errors={'name': ['Nama kategori sudah terdaftar.']},
                )

        if 'slug' in data and data['slug']:
            existing_slug = (
                dbsession.query(Category)
                .filter(
                    Category.slug == data['slug'],
                    Category.id != category_id,
                )
                .first()
            )
            if existing_slug:
                raise ConflictError(
                    'Slug kategori sudah digunakan.',
                    errors={'slug': ['Slug kategori sudah terdaftar.']},
                )

        for key, value in data.items():
            if key == 'slug' and not value:
                continue
            setattr(category, key, value)

        dbsession.flush()
        return category

    @staticmethod
    def delete(dbsession, category_id):
        category = CategoryService.get_by_id(dbsession, category_id)
        if not category:
            raise NotFoundError('Kategori tidak ditemukan.')

        active_products_count = (
            dbsession.query(Product)
            .filter(
                Product.category_id == category_id,
                Product.is_active == True,  # noqa: E712
            )
            .count()
        )
        if active_products_count > 0:
            raise ConflictError(
                'Kategori tidak dapat dihapus karena masih memiliki produk aktif.',
                errors={
                    'category_id': [
                        f'Masih terdapat {active_products_count} produk aktif pada kategori ini.'
                    ]
                },
            )

        category.is_active = False
        dbsession.flush()
        return True
