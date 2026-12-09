from marshmallow import Schema, fields, pre_load, validate

from .category import CategorySummarySchema


def _strip_product_strings(data):
    """Membersihkan spasi di awal/akhir field string produk."""
    if not isinstance(data, dict):
        return data
    cleaned = dict(data)
    for key in ('name', 'sku', 'description'):
        if key in cleaned and isinstance(cleaned[key], str):
            cleaned[key] = cleaned[key].strip()
    if 'sku' in cleaned and isinstance(cleaned['sku'], str):
        cleaned['sku'] = cleaned['sku'].upper()
    return cleaned


class ProductSchema(Schema):
    """Schema serialisasi output produk beserta informasi kategori relasionalnya."""

    id = fields.Int(dump_only=True)
    category_id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    sku = fields.Str(dump_only=True)
    description = fields.Str(dump_only=True, allow_none=True)
    price = fields.Float(dump_only=True)
    stock = fields.Int(dump_only=True)
    is_active = fields.Bool(dump_only=True)
    category = fields.Nested(CategorySummarySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ProductCreateSchema(Schema):
    """Schema validasi input pembuatan produk baru."""

    category_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error='category_id harus bilangan bulat positif.'),
    )
    name = fields.Str(
        required=True,
        validate=validate.Length(
            min=2,
            max=150,
            error='Nama produk harus antara 2 hingga 150 karakter.',
        ),
    )
    sku = fields.Str(
        required=True,
        validate=[
            validate.Length(
                min=2,
                max=50,
                error='SKU harus antara 2 hingga 50 karakter.',
            ),
            validate.Regexp(
                r'^[A-Za-z0-9\-_]+$',
                error='SKU hanya boleh berisi huruf, angka, tanda hubung (-), atau garis bawah (_).',
            ),
        ],
    )
    description = fields.Str(
        required=False,
        allow_none=True,
        validate=validate.Length(max=2000),
    )
    price = fields.Decimal(
        required=True,
        as_string=False,
        places=2,
        validate=validate.Range(
            min=0,
            min_inclusive=False,
            error='Harga produk harus lebih besar dari 0.',
        ),
    )
    stock = fields.Int(
        required=False,
        load_default=0,
        validate=validate.Range(min=0, error='Stok produk tidak boleh negatif.'),
    )

    @pre_load
    def normalize_inputs(self, data, **kwargs):
        return _strip_product_strings(data)


class ProductUpdateSchema(Schema):
    """Schema validasi input pembaruan produk."""

    category_id = fields.Int(
        required=False,
        validate=validate.Range(min=1, error='category_id harus bilangan bulat positif.'),
    )
    name = fields.Str(
        required=False,
        validate=validate.Length(
            min=2,
            max=150,
            error='Nama produk harus antara 2 hingga 150 karakter.',
        ),
    )
    sku = fields.Str(
        required=False,
        validate=[
            validate.Length(
                min=2,
                max=50,
                error='SKU harus antara 2 hingga 50 karakter.',
            ),
            validate.Regexp(
                r'^[A-Za-z0-9\-_]+$',
                error='SKU hanya boleh berisi huruf, angka, tanda hubung (-), atau garis bawah (_).',
            ),
        ],
    )
    description = fields.Str(
        required=False,
        allow_none=True,
        validate=validate.Length(max=2000),
    )
    price = fields.Decimal(
        required=False,
        as_string=False,
        places=2,
        validate=validate.Range(
            min=0,
            min_inclusive=False,
            error='Harga produk harus lebih besar dari 0.',
        ),
    )
    stock = fields.Int(
        required=False,
        validate=validate.Range(min=0, error='Stok produk tidak boleh negatif.'),
    )
    is_active = fields.Bool(required=False)

    @pre_load
    def normalize_inputs(self, data, **kwargs):
        return _strip_product_strings(data)
