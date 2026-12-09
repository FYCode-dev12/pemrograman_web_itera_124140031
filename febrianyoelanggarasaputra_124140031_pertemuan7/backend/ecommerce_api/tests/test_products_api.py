def _create_sample_category(testapp, name='Laptop & Tablet'):
    res = testapp.post_json('/api/v1/categories', {'name': name}, status=201)
    return res.json['data']


def test_products_crud_and_filtering(testapp):
    """Menguji CRUD lengkap Product, nested Category, serta filter pencarian."""
    cat_a = _create_sample_category(testapp, 'Laptop')
    cat_b = _create_sample_category(testapp, 'Aksesoris')

    # Create 2 produk di kategori berbeda
    p1 = testapp.post_json(
        '/api/v1/products',
        {
            'category_id': cat_a['id'],
            'name': 'ThinkPad X1 Carbon',
            'sku': 'LPT-X1C-01',
            'description': 'Ultrabook bisnis ringan.',
            'price': 24500000,
            'stock': 5,
        },
        status=201,
    ).json['data']
    assert p1['category']['id'] == cat_a['id']
    assert p1['category']['name'] == 'Laptop'
    assert p1['price'] == 24500000.0

    p2 = testapp.post_json(
        '/api/v1/products',
        {
            'category_id': cat_b['id'],
            'name': 'USB-C Dock 8-in-1',
            'sku': 'ACC-DOCK-02',
            'price': 550000,
            'stock': 30,
        },
        status=201,
    ).json['data']

    # Filter berdasarkan category_id
    res = testapp.get(f"/api/v1/products?category_id={cat_a['id']}", status=200)
    assert res.json['meta']['total'] == 1
    assert res.json['data'][0]['id'] == p1['id']

    # Filter pencarian nama/SKU
    res = testapp.get('/api/v1/products?search=DOCK', status=200)
    assert res.json['meta']['total'] == 1
    assert res.json['data'][0]['id'] == p2['id']

    # Detail kategori ikut menampilkan daftar produk relasional
    cat_detail = testapp.get(f"/api/v1/categories/{cat_a['id']}", status=200).json['data']
    assert cat_detail['product_count'] == 1
    assert len(cat_detail['products']) == 1
    assert cat_detail['products'][0]['sku'] == 'LPT-X1C-01'

    # Update produk (termasuk memindahkan kategori dan mengubah stok)
    updated = testapp.put_json(
        f"/api/v1/products/{p2['id']}",
        {'category_id': cat_a['id'], 'stock': 25, 'price': 525000},
        status=200,
    ).json['data']
    assert updated['category_id'] == cat_a['id']
    assert updated['stock'] == 25
    assert updated['price'] == 525000.0

    # Hapus produk lalu pastikan 404
    testapp.delete(f"/api/v1/products/{p1['id']}", status=200)
    testapp.get(f"/api/v1/products/{p1['id']}", status=404)


def test_product_validation_errors(testapp):
    """Menguji validasi Marshmallow & integritas relasi pada endpoint Product."""
    cat = _create_sample_category(testapp, 'Jaringan')

    # Kategori tujuan tidak ada -> 404
    res = testapp.post_json(
        '/api/v1/products',
        {
            'category_id': 99999,
            'name': 'Router WiFi 6',
            'sku': 'NET-WF6-01',
            'price': 850000,
            'stock': 4,
        },
        status=404,
    )
    assert res.json['status'] == 'error'

    # Harga <= 0 dan stok negatif ditolak Marshmallow -> 400
    res = testapp.post_json(
        '/api/v1/products',
        {
            'category_id': cat['id'],
            'name': 'Switch Gigabit',
            'sku': 'NET-SW-01',
            'price': -1000,
            'stock': -5,
        },
        status=400,
    )
    assert res.json['status'] == 'error'
    assert 'price' in res.json['errors']
    assert 'stock' in res.json['errors']

    # Duplikasi SKU ditolak 400
    testapp.post_json(
        '/api/v1/products',
        {
            'category_id': cat['id'],
            'name': 'Router Dual Band',
            'sku': 'NET-RTR-01',
            'price': 450000,
            'stock': 10,
        },
        status=201,
    )
    dup = testapp.post_json(
        '/api/v1/products',
        {
            'category_id': cat['id'],
            'name': 'Router Lain',
            'sku': 'net-rtr-01',
            'price': 490000,
            'stock': 3,
        },
        status=400,
    )
    assert dup.json['status'] == 'error'
    assert 'sku' in dup.json['errors']
