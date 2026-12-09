from marshmallow import ValidationError
from pyramid.view import view_config

from ..schemas import ProductCreateSchema, ProductSchema, ProductUpdateSchema
from ..services import ProductService, ServiceError
from .utils import error_response, parse_int_param, parse_json_body, success_response

product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
product_create_schema = ProductCreateSchema()
product_update_schema = ProductUpdateSchema()


@view_config(route_name='products', request_method='GET', renderer='json')
def list_products(request):
    """Menampilkan daftar produk aktif dengan filter opsional category_id dan search."""
    category_id = None
    raw_cat_id = request.params.get('category_id')
    if raw_cat_id not in (None, ''):
        category_id, param_err = parse_int_param(raw_cat_id, field_name='category_id')
        if param_err:
            return error_response(request, 400, param_err)

    search = request.params.get('search')
    products = ProductService.get_all(
        request.dbsession,
        category_id=category_id,
        search=search,
    )
    serialized = products_schema.dump(products)
    return success_response(
        request,
        serialized,
        meta={'total': len(serialized)},
    )


@view_config(route_name='products', request_method='POST', renderer='json')
def create_product(request):
    """Menambahkan produk baru yang berelasi ke kategori valid."""
    payload, parse_err = parse_json_body(request)
    if parse_err:
        return error_response(request, 400, parse_err)

    try:
        validated = product_create_schema.load(payload)
    except ValidationError as exc:
        return error_response(request, 400, 'Validasi data gagal.', errors=exc.messages)

    try:
        product = ProductService.create(request.dbsession, validated)
    except ServiceError as exc:
        return error_response(request, exc.status_code, exc.message, errors=exc.errors)

    return success_response(
        request,
        product_schema.dump(product),
        status=201,
        message='Produk berhasil ditambahkan.',
    )


@view_config(route_name='product_detail', request_method='GET', renderer='json')
def get_product(request):
    """Menampilkan detail produk berdasarkan ID beserta kategori relasionalnya."""
    product_id, param_err = parse_int_param(request.matchdict.get('id'))
    if param_err:
        return error_response(request, 400, param_err)

    product = ProductService.get_by_id(request.dbsession, product_id)
    if not product:
        return error_response(request, 404, 'Produk tidak ditemukan.')

    return success_response(request, product_schema.dump(product))


@view_config(route_name='product_detail', request_method='PUT', renderer='json')
@view_config(route_name='product_detail', request_method='PATCH', renderer='json')
def update_product(request):
    """Memperbarui informasi produk berdasarkan ID."""
    product_id, param_err = parse_int_param(request.matchdict.get('id'))
    if param_err:
        return error_response(request, 400, param_err)

    payload, parse_err = parse_json_body(request)
    if parse_err:
        return error_response(request, 400, parse_err)

    try:
        validated = product_update_schema.load(payload)
    except ValidationError as exc:
        return error_response(request, 400, 'Validasi data gagal.', errors=exc.messages)

    try:
        product = ProductService.update(request.dbsession, product_id, validated)
    except ServiceError as exc:
        return error_response(request, exc.status_code, exc.message, errors=exc.errors)

    return success_response(
        request,
        product_schema.dump(product),
        message='Produk berhasil diperbarui.',
    )


@view_config(route_name='product_detail', request_method='DELETE', renderer='json')
def delete_product(request):
    """Menghapus produk (soft delete) berdasarkan ID."""
    product_id, param_err = parse_int_param(request.matchdict.get('id'))
    if param_err:
        return error_response(request, 400, param_err)

    try:
        ProductService.delete(request.dbsession, product_id)
    except ServiceError as exc:
        return error_response(request, exc.status_code, exc.message, errors=exc.errors)

    return success_response(
        request,
        {'id': product_id},
        message='Produk berhasil dihapus.',
    )
