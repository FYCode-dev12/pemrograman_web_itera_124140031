from marshmallow import ValidationError
from pyramid.view import view_config

from ..schemas import (
    CategoryCreateSchema,
    CategoryDetailSchema,
    CategorySchema,
    CategoryUpdateSchema,
)
from ..services import CategoryService, ServiceError
from .utils import error_response, parse_int_param, parse_json_body, success_response

category_schema = CategorySchema()
categories_schema = CategorySchema(many=True)
category_detail_schema = CategoryDetailSchema()
category_create_schema = CategoryCreateSchema()
category_update_schema = CategoryUpdateSchema()


@view_config(route_name='categories', request_method='GET', renderer='json')
def list_categories(request):
    """Menampilkan seluruh kategori aktif beserta jumlah produknya."""
    search = request.params.get('search')
    categories = CategoryService.get_all(request.dbsession, search=search)
    serialized = categories_schema.dump(categories)
    return success_response(
        request,
        serialized,
        meta={'total': len(serialized)},
    )


@view_config(route_name='categories', request_method='POST', renderer='json')
def create_category(request):
    """Membuat kategori baru dengan validasi Marshmallow."""
    payload, parse_err = parse_json_body(request)
    if parse_err:
        return error_response(request, 400, parse_err)

    try:
        validated = category_create_schema.load(payload)
    except ValidationError as exc:
        return error_response(request, 400, 'Validasi data gagal.', errors=exc.messages)

    try:
        category = CategoryService.create(request.dbsession, validated)
    except ServiceError as exc:
        return error_response(request, exc.status_code, exc.message, errors=exc.errors)

    return success_response(
        request,
        category_schema.dump(category),
        status=201,
        message='Kategori berhasil dibuat.',
    )


@view_config(route_name='category_detail', request_method='GET', renderer='json')
def get_category(request):
    """Menampilkan detail kategori beserta daftar produk di dalamnya."""
    category_id, param_err = parse_int_param(request.matchdict.get('id'))
    if param_err:
        return error_response(request, 400, param_err)

    category = CategoryService.get_by_id(request.dbsession, category_id)
    if not category:
        return error_response(request, 404, 'Kategori tidak ditemukan.')

    return success_response(request, category_detail_schema.dump(category))


@view_config(route_name='category_detail', request_method='PUT', renderer='json')
@view_config(route_name='category_detail', request_method='PATCH', renderer='json')
def update_category(request):
    """Memperbarui data kategori berdasarkan ID."""
    category_id, param_err = parse_int_param(request.matchdict.get('id'))
    if param_err:
        return error_response(request, 400, param_err)

    payload, parse_err = parse_json_body(request)
    if parse_err:
        return error_response(request, 400, parse_err)

    try:
        validated = category_update_schema.load(payload)
    except ValidationError as exc:
        return error_response(request, 400, 'Validasi data gagal.', errors=exc.messages)

    try:
        category = CategoryService.update(request.dbsession, category_id, validated)
    except ServiceError as exc:
        return error_response(request, exc.status_code, exc.message, errors=exc.errors)

    return success_response(
        request,
        category_schema.dump(category),
        message='Kategori berhasil diperbarui.',
    )


@view_config(route_name='category_detail', request_method='DELETE', renderer='json')
def delete_category(request):
    """Menghapus kategori (soft delete) jika tidak memiliki produk aktif."""
    category_id, param_err = parse_int_param(request.matchdict.get('id'))
    if param_err:
        return error_response(request, 400, param_err)

    try:
        CategoryService.delete(request.dbsession, category_id)
    except ServiceError as exc:
        return error_response(request, exc.status_code, exc.message, errors=exc.errors)

    return success_response(
        request,
        {'id': category_id},
        message='Kategori berhasil dihapus.',
    )
