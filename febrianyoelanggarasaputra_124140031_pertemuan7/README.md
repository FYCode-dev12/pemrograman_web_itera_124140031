# Praktikum Pengembangan Aplikasi Web — Pertemuan 7
## RESTful API E-Commerce (Category & Product) dengan Pyramid, SQLAlchemy, Alembic, Marshmallow, PostgreSQL, Pytest & React

---

### Identitas Praktikan
* **Nama**: Febrian Yoel Anggara Saputra
* **NIM**: 124140031
* **Kelas**: RB
* **Program Studi**: Teknik Informatika
* **Institusi**: Institut Teknologi Sumatera (ITERA)

---

## 1. Deskripsi Proyek & Relasi Antar Model

Aplikasi ini merupakan implementasi backend **RESTful API** berbasis **Framework Pyramid** beserta bonus antarmuka web **React + Vite + Tailwind CSS v4** untuk mengelola katalog e-commerce.

### Arsitektur & Relasi Database (One-to-Many)
Backend menerapkan pemisahan tanggung jawab ke dalam lapisan **Models**, **Schemas (Marshmallow)**, **Services**, **Views**, dan **Routes**:

1. **Model `Category` (`categories`)**
   * Kolom utama: `id`, `name` (unik, wajib), `slug` (unik, wajib, terindeks), `description`, `is_active`, `created_at`, `updated_at`.
   * Relasi ORM: `products = relationship('Product', back_populates='category', cascade='all, delete-orphan')` (sisi **One**).
2. **Model `Product` (`products`)**
   * Kolom utama: `id`, `category_id` (`ForeignKey('categories.id', ondelete='RESTRICT')`), `name`, `sku` (unik, wajib), `description`, `price` (`Numeric(12, 2)`), `stock`, `is_active`, `created_at`, `updated_at`.
   * Relasi ORM: `category = relationship('Category', back_populates='products')` (sisi **Many**).

### Aturan Bisnis & Validasi Data
* **Marshmallow (`marshmallow<4.0.0`)**: memvalidasi panjang teks, format regex `slug` dan `sku`, harga harus lebih besar dari `0`, serta stok tidak boleh negatif (`>= 0`).
* **Service Layer**: memastikan keunikan nama/slug kategori dan SKU produk, memverifikasi keberadaan `category_id` saat membuat atau mengubah produk, serta menolak penghapusan kategori yang masih memiliki produk aktif (`HTTP 400 Bad Request`).

---

## 2. Daftar Endpoint REST API (`/api/v1`)

| Method | Endpoint | Deskripsi |
| :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Status layanan API |
| `GET` | `/api/v1/categories` | Daftar kategori aktif beserta `product_count` (mendukung `?search=`) |
| `POST` | `/api/v1/categories` | Membuat kategori baru (`slug` otomatis jika dikosongkan) |
| `GET` | `/api/v1/categories/{id}` | Detail kategori beserta daftar produk aktif di dalamnya |
| `PUT` / `PATCH` | `/api/v1/categories/{id}` | Memperbarui data kategori |
| `DELETE` | `/api/v1/categories/{id}` | Soft delete kategori (ditolak jika masih memiliki produk aktif) |
| `GET` | `/api/v1/products` | Daftar produk aktif beserta nested `category` (mendukung `?category_id=` & `?search=`) |
| `POST` | `/api/v1/products` | Menambahkan produk baru ke kategori yang valid |
| `GET` | `/api/v1/products/{id}` | Detail produk beserta informasi relasi kategorinya |
| `PUT` / `PATCH` | `/api/v1/products/{id}` | Memperbarui data produk / memindahkan kategori |
| `DELETE` | `/api/v1/products/{id}` | Soft delete produk |

---

## 3. Cara Instalasi & Konfigurasi Backend

### A. Masuk ke Direktori Backend & Buat Virtual Environment
```bash
cd febrianyoelanggarasaputra_124140031_pertemuan7/backend
python3 -m venv venv
source venv/bin/activate
```

### B. Install Dependensi
```bash
pip install -e ".[testing]"
```

### C. Konfigurasi `.env` & PostgreSQL
Salin `.env.example` menjadi `.env`:
```bash
cp .env.example .env
```
Sesuaikan nilai `DATABASE_URL` dan `CORS_ORIGINS` pada file `.env`, contoh:
```dotenv
DATABASE_URL=postgresql://pyramid_user:pyramid_pass@localhost:5432/ecommerce_p7
CORS_ORIGINS=http://localhost:5173
```
*(Pastikan database PostgreSQL yang dituju sudah dibuat sebelum menjalankan migrasi. Jika memakai satu database bersama dengan schema terpisah, dapat pula menggunakan parameter `?options=-csearch_path%3Decommerce_p7` pada `DATABASE_URL`.)*

---

## 4. Migrasi Database Alembic & Seeding Data

Generate file migrasi (jika ada perubahan model) dan terapkan skema tabel ke PostgreSQL:
```bash
alembic -c development.ini upgrade head
```
*(Untuk membuat revisi baru: `alembic -c development.ini revision --autogenerate -m "Pesan migrasi"`.)*

Isi data awal (seed idempoten 4 kategori dan 6 produk):
```bash
initialize_ecommerce_db development.ini
```

---

## 5. Menjalankan Server Backend (`pserve`)

Jalankan server Pyramid di `http://localhost:6543`:
```bash
pserve development.ini --reload
```

---

## 6. Menjalankan Pengujian (`pytest`)

Pengujian menggunakan SQLite in-memory terisolasi (`StaticPool` + `PRAGMA foreign_keys=ON`) dan `WebTest` sehingga tidak mengganggu database PostgreSQL development:
```bash
pytest -v
```
Cakupan pengujian mencakup:
* Relasi ORM & constraint `ForeignKey` pada model `Category` dan `Product`.
* CRUD lengkap endpoint `/api/v1/categories` beserta validasi Marshmallow, pengecekan duplikasi, perlindungan hapus kategori berproduk aktif, dan header CORS `OPTIONS`.
* CRUD lengkap endpoint `/api/v1/products` beserta nested relasi kategori, query filter `?category_id=` & `?search=`, serta validasi harga/stok/SKU.

---

## 7. Bonus: Menjalankan Frontend React (Vite + Tailwind CSS v4)

Buka terminal baru, lalu masuk ke direktori `frontend`:
```bash
cd febrianyoelanggarasaputra_124140031_pertemuan7/frontend
npm install
npm run dev
```
Aplikasi frontend dapat diakses pada **`http://localhost:5173`** dan berkomunikasi langsung dengan backend Pyramid pada `http://localhost:6543/api/v1` (dapat dikustomisasi melalui variabel `VITE_API_URL`).

---

## 8. Dokumentasi (Screenshot)

Seluruh tangkapan layar tersimpan di folder [`docs/`](docs/).

### A. Backend: Server, Migrasi & Pengujian

**Server Pyramid berjalan (`pserve`)**

![01_server_pserve](docs/01_server_pserve.png)

**Riwayat & status migrasi Alembic**

![02_alembic_migration](docs/02_alembic_migration.png)

**Hasil `pytest -v`: 8 tes lulus**

![03_pytest](docs/03_pytest.png)

### B. Endpoint Category & Product

**`GET /api/v1/health`**

![04_health](docs/04_health.png)

**`GET /api/v1/categories` beserta `product_count`**

![05_categories_get_all](docs/05_categories_get_all.png)

**`GET /api/v1/categories/1` beserta daftar produknya**

![06_categories_get_detail](docs/06_categories_get_detail.png)

**`POST /api/v1/categories` (slug dibuat otomatis)**

![07_categories_post](docs/07_categories_post.png)

**`POST /api/v1/categories` gagal validasi Marshmallow (400)**

![08_categories_post_error_400](docs/08_categories_post_error_400.png)

**`GET /api/v1/products?category_id=1` dengan nested `category`**

![09_products_get_all](docs/09_products_get_all.png)

**`POST /api/v1/products`**

![10_products_post](docs/10_products_post.png)

**`POST /api/v1/products` gagal validasi SKU/harga/stok (400)**

![11_products_post_error_400](docs/11_products_post_error_400.png)

**`GET /api/v1/products/{id}`**

![12_products_get_detail](docs/12_products_get_detail.png)

**`PUT /api/v1/products/{id}` (ubah harga & stok)**

![13_products_put](docs/13_products_put.png)

**`DELETE /api/v1/categories/{id}` ditolak karena masih ada produk aktif (400)**

![14_categories_delete_blocked](docs/14_categories_delete_blocked.png)

**`DELETE /api/v1/products/{id}` beserta header CORS**

![15_products_delete](docs/15_products_delete.png)

**`GET /api/v1/products/{id}` setelah dihapus (404)**

![16_products_get_404](docs/16_products_get_404.png)

**`DELETE /api/v1/categories/{id}` berhasil setelah produknya dihapus**

![17_categories_delete](docs/17_categories_delete.png)

### C. Bonus: Frontend React

**Frontend: halaman Ringkasan Inventaris**

![18_frontend_dashboard](docs/18_frontend_dashboard.png)

**Frontend: Katalog Produk**

![19_frontend_products](docs/19_frontend_products.png)

**Frontend: Detail Produk**

![20_frontend_product_detail](docs/20_frontend_product_detail.png)

**Frontend: form produk menampilkan pesan validasi dari server**

![21_frontend_product_form_validation](docs/21_frontend_product_form_validation.png)

**Frontend: Manajemen Kategori**

![22_frontend_categories](docs/22_frontend_categories.png)

---

## 9. Struktur Direktori

```text
febrianyoelanggarasaputra_124140031_pertemuan7/
├── .gitignore
├── README.md
├── docs/                 # screenshot dokumentasi
├── backend/
│   ├── .env.example
│   ├── development.ini
│   ├── production.ini
│   ├── testing.ini
│   ├── pytest.ini
│   ├── setup.py
│   └── ecommerce_api/
│       ├── __init__.py
│       ├── routes.py
│       ├── alembic/
│       │   ├── env.py
│       │   └── versions/
│       ├── models/
│       │   ├── base.py
│       │   ├── category.py
│       │   ├── meta.py
│       │   └── product.py
│       ├── schemas/
│       │   ├── category.py
│       │   └── product.py
│       ├── services/
│       │   ├── category_service.py
│       │   ├── exceptions.py
│       │   └── product_service.py
│       ├── views/
│       │   ├── category.py
│       │   ├── cors.py
│       │   ├── health.py
│       │   ├── product.py
│       │   └── utils.py
│       ├── scripts/
│       │   └── initialize_db.py
│       └── tests/
│           ├── conftest.py
│           ├── test_categories_api.py
│           ├── test_models.py
│           └── test_products_api.py
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── index.css
        ├── main.jsx
        ├── components/
        │   ├── FeedbackBanner.jsx
        │   ├── Layout.jsx
        │   └── Navbar.jsx
        ├── pages/
        │   ├── CategoriesPage.jsx
        │   ├── DashboardPage.jsx
        │   ├── ProductDetailPage.jsx
        │   ├── ProductFormPage.jsx
        │   └── ProductsPage.jsx
        └── services/
            └── api.js
```
