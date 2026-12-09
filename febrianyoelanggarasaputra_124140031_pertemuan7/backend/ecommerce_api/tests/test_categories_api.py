def test_categories_crud_lifecycle(testapp):
    """Menguji alur lengkap CRUD Category: Create, List, Detail, Update, Delete."""
    # 1. List awal kosong
    res = testapp.get('/api/v1/categories', status=200)
    assert res.json['status'] == 'success'
    assert res.json['data'] == []
    assert 'Access-Control-Allow-Origin' in res.headers

    # 2. Create kategori baru (slug otomatis dibuat)
    res = testapp.post_json(
        '/api/v1/categories',
        {
            'name': 'Elektronik Gaming',
            'description': 'Perangkat gaming PC dan konsol.',
        },
        status=201,
    )
    created = res.json['data']
    cat_id = created['id']
    assert created['name'] == 'Elektronik Gaming'
    assert created['slug'] == 'elektronik-gaming'
    assert created['product_count'] == 0

    # 3. Get detail kategori
    res = testapp.get(f'/api/v1/categories/{cat_id}', status=200)
    assert res.json['data']['id'] == cat_id
    assert res.json['data']['products'] == []

    # 4. Update kategori
    res = testapp.put_json(
        f'/api/v1/categories/{cat_id}',
        {'name': 'Gaming & Aksesoris', 'slug': 'gaming-aksesoris'},
        status=200,
    )
    assert res.json['data']['name'] == 'Gaming & Aksesoris'
    assert res.json['data']['slug'] == 'gaming-aksesoris'

    # 5. Delete kategori kosong berhasil dan tidak lagi ditemukan (404)
    testapp.delete(f'/api/v1/categories/{cat_id}', status=200)
    testapp.get(f'/api/v1/categories/{cat_id}', status=404)


def test_category_validation_and_duplicate_checks(testapp):
    """Menguji validasi Marshmallow serta pencegahan duplikasi nama/slug kategori."""
    # Nama kosong/pendek ditolak 400
    res = testapp.post_json('/api/v1/categories', {'name': 'A'}, status=400)
    assert res.json['status'] == 'error'
    assert 'name' in res.json['errors']

    # Slug tidak valid ditolak 400
    res = testapp.post_json(
        '/api/v1/categories',
        {'name': 'Kategori Valid', 'slug': 'Slug Tidak Valid!'},
        status=400,
    )
    assert res.json['status'] == 'error'
    assert 'slug' in res.json['errors']

    # Duplikasi nama kategori ditolak 400
    testapp.post_json('/api/v1/categories', {'name': 'Kamera'}, status=201)
    res = testapp.post_json('/api/v1/categories', {'name': 'Kamera'}, status=400)
    assert res.json['status'] == 'error'
    assert 'name' in res.json['errors']


def test_cannot_delete_category_with_active_products(testapp):
    """Kategori yang masih memiliki produk aktif harus ditolak saat dihapus."""
    cat_res = testapp.post_json(
        '/api/v1/categories',
        {'name': 'Peripherals'},
        status=201,
    )
    cat_id = cat_res.json['data']['id']

    prod_res = testapp.post_json(
        '/api/v1/products',
        {
            'category_id': cat_id,
            'name': 'Webcam HD 1080p',
            'sku': 'PER-CAM-01',
            'price': 450000,
            'stock': 10,
        },
        status=201,
    )
    prod_id = prod_res.json['data']['id']

    # Gagal hapus kategori selama produk masih aktif
    err_res = testapp.delete(f'/api/v1/categories/{cat_id}', status=400)
    assert err_res.json['status'] == 'error'

    # Setelah produk dihapus, kategori dapat dihapus
    testapp.delete(f'/api/v1/products/{prod_id}', status=200)
    testapp.delete(f'/api/v1/categories/{cat_id}', status=200)


def test_cors_preflight_options(testapp):
    """Memastikan OPTIONS preflight mengembalikan 204 dengan header CORS."""
    res = testapp.options('/api/v1/products', status=204)
    assert 'Access-Control-Allow-Methods' in res.headers
    assert 'Access-Control-Allow-Headers' in res.headers
