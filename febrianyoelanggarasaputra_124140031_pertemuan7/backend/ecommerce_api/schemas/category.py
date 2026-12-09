from marshmallow import Schema, fields, pre_load, validate


def _strip_category_strings(data):
    """Membersihkan spasi berlebih dan menormalkan slug kosong menjadi None."""
    if not isinstance(data, dict):
        return data
    cleaned = dict(data)
    for key in ('name', 'slug', 'description'):
        if key in cleaned and isinstance(cleaned[key], str):
            cleaned[key] = cleaned[key].strip()
    if cleaned.get('slug') == '':
        cleaned['slug'] = None
    return cleaned


class CategorySummarySchema(Schema):
    """Ringkasan kategori untuk disematkan pada response produk."""

    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    slug = fields.Str(dump_only=True)
    is_active = fields.Bool(dump_only=True)


class ProductInCategorySchema(Schema):
    """Ringkasan produk saat ditampilkan di detail kategori."""

    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    sku = fields.Str(dump_only=True)
    price = fields.Float(dump_only=True)
    stock = fields.Int(dump_only=True)
    is_active = fields.Bool(dump_only=True)


class CategorySchema(Schema):
    """Schema serialisasi lengkap untuk entitas Category."""

    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    slug = fields.Str(dump_only=True)
    description = fields.Str(dump_only=True, allow_none=True)
    is_active = fields.Bool(dump_only=True)
    product_count = fields.Method('get_product_count', dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    def get_product_count(self, obj):
        return sum(1 for p in obj.products if p.is_active)


class CategoryDetailSchema(CategorySchema):
    """Schema detail kategori beserta daftar produk aktif di dalamnya."""

    products = fields.Method('get_active_products', dump_only=True)

    def get_active_products(self, obj):
        active_items = [p for p in obj.products if p.is_active]
        return ProductInCategorySchema(many=True).dump(active_items)


class CategoryCreateSchema(Schema):
    """Schema validasi input pembuatan kategori baru."""

    name = fields.Str(
        required=True,
        validate=validate.Length(
            min=2,
            max=100,
            error='Nama kategori harus antara 2 hingga 100 karakter.',
        ),
    )
    slug = fields.Str(
        required=False,
        allow_none=True,
        validate=[
            validate.Length(min=2, max=120),
            validate.Regexp(
                r'^[a-z0-9]+(?:-[a-z0-9]+)*$',
                error='Slug hanya boleh berisi huruf kecil, angka, dan tanda hubung (-).',
            ),
        ],
    )
    description = fields.Str(
        required=False,
        allow_none=True,
        validate=validate.Length(max=1000),
    )

    @pre_load
    def normalize_inputs(self, data, **kwargs):
        return _strip_category_strings(data)


class CategoryUpdateSchema(Schema):
    """Schema validasi input pembaruan kategori."""

    name = fields.Str(
        required=False,
        validate=validate.Length(
            min=2,
            max=100,
            error='Nama kategori harus antara 2 hingga 100 karakter.',
        ),
    )
    slug = fields.Str(
        required=False,
        allow_none=True,
        validate=[
            validate.Length(min=2, max=120),
            validate.Regexp(
                r'^[a-z0-9]+(?:-[a-z0-9]+)*$',
                error='Slug hanya boleh berisi huruf kecil, angka, dan tanda hubung (-).',
            ),
        ],
    )
    description = fields.Str(
        required=False,
        allow_none=True,
        validate=validate.Length(max=1000),
    )
    is_active = fields.Bool(required=False)

    @pre_load
    def normalize_inputs(self, data, **kwargs):
        return _strip_category_strings(data)
