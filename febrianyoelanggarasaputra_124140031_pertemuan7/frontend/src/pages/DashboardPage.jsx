import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, RefreshCw } from 'lucide-react';
import { api, formatRupiah } from '../services/api';
import FeedbackBanner from '../components/FeedbackBanner';

export default function DashboardPage() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [prodRes, catRes] = await Promise.all([
        api.getProducts(),
        api.getCategories(),
      ]);
      setProducts(prodRes.data || []);
      setCategories(catRes.data || []);
    } catch (err) {
      setError(err.message || 'Gagal memuat ringkasan data dari API.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const totalStock = products.reduce((acc, item) => acc + Number(item.stock || 0), 0);
  const totalValue = products.reduce(
    (acc, item) => acc + Number(item.price || 0) * Number(item.stock || 0),
    0
  );

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-serif text-4xl tracking-tight text-stone-950">
            Ringkasan Inventaris
          </h1>
          <p className="mt-1.5 max-w-2xl text-sm text-stone-600">
            Pantau stok produk dan distribusi kategori secara langsung melalui REST API Pyramid &amp; PostgreSQL.
          </p>
        </div>

        <button
          type="button"
          onClick={loadData}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg border border-stone-300 bg-white px-3.5 py-2 text-sm font-medium text-stone-800 transition-colors hover:bg-stone-100 disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} aria-hidden="true" />
          <span>Muat Ulang</span>
        </button>
      </div>

      {error && (
        <FeedbackBanner
          type="error"
          message={`${error} Pastikan backend Pyramid berjalan di http://localhost:6543.`}
          onDismiss={() => setError('')}
        />
      )}

      {loading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, idx) => (
            <div
              key={idx}
              className="h-24 animate-pulse rounded-xl border border-stone-200 bg-white"
            />
          ))}
        </div>
      ) : (
        <>
          <section
            aria-label="Statistik utama"
            className="grid gap-px overflow-hidden rounded-xl border border-stone-200 bg-stone-200 sm:grid-cols-2 lg:grid-cols-4"
          >
            <div className="bg-white p-5">
              <p className="text-xs font-medium text-stone-600">Produk Aktif</p>
              <p className="mt-2 text-2xl font-bold tabular-nums text-stone-950">
                {products.length}
              </p>
            </div>
            <div className="bg-white p-5">
              <p className="text-xs font-medium text-stone-600">Kategori</p>
              <p className="mt-2 text-2xl font-bold tabular-nums text-stone-950">
                {categories.length}
              </p>
            </div>
            <div className="bg-white p-5">
              <p className="text-xs font-medium text-stone-600">Total Unit Stok</p>
              <p className="mt-2 text-2xl font-bold tabular-nums text-stone-950">
                {totalStock.toLocaleString('id-ID')}
              </p>
            </div>
            <div className="bg-white p-5">
              <p className="text-xs font-medium text-stone-600">Valuasi Inventaris</p>
              <p className="mt-2 text-2xl font-bold tabular-nums text-emerald-900">
                {formatRupiah(totalValue)}
              </p>
            </div>
          </section>

          <div className="grid gap-8 lg:grid-cols-5">
            <section className="space-y-4 lg:col-span-3">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-stone-950">Produk Terbaru</h2>
                <Link
                  to="/products"
                  className="inline-flex items-center gap-1 text-sm font-medium text-emerald-800 hover:text-emerald-950"
                >
                  <span>Kelola semua</span>
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
              </div>

              <div className="overflow-hidden rounded-xl border border-stone-200 bg-white">
                {products.length === 0 ? (
                  <div className="p-8 text-center text-sm text-stone-600">
                    Belum ada produk terdaftar.{' '}
                    <Link to="/products/new" className="font-semibold text-emerald-800 underline">
                      Tambah produk pertama
                    </Link>
                    .
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm">
                      <thead className="border-b border-stone-200 bg-stone-50 text-xs font-semibold text-stone-600">
                        <tr>
                          <th className="px-4 py-3">Produk</th>
                          <th className="px-4 py-3">Kategori</th>
                          <th className="px-4 py-3 text-right">Harga</th>
                          <th className="px-4 py-3 text-right">Stok</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-stone-100">
                        {products.slice(0, 5).map((item) => (
                          <tr key={item.id} className="hover:bg-stone-50/70">
                            <td className="px-4 py-3">
                              <Link
                                to={`/products/${item.id}`}
                                className="font-medium text-stone-950 hover:text-emerald-800 hover:underline"
                              >
                                {item.name}
                              </Link>
                              <div className="font-mono text-xs text-stone-500">{item.sku}</div>
                            </td>
                            <td className="px-4 py-3 text-stone-700">
                              {item.category?.name || '-'}
                            </td>
                            <td className="px-4 py-3 text-right font-medium tabular-nums text-stone-900">
                              {formatRupiah(item.price)}
                            </td>
                            <td className="px-4 py-3 text-right tabular-nums text-stone-700">
                              {item.stock}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </section>

            <section className="space-y-4 lg:col-span-2">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-stone-950">Distribusi Kategori</h2>
                <Link
                  to="/categories"
                  className="inline-flex items-center gap-1 text-sm font-medium text-emerald-800 hover:text-emerald-950"
                >
                  <span>Kelola kategori</span>
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
              </div>

              <div className="divide-y divide-stone-100 overflow-hidden rounded-xl border border-stone-200 bg-white">
                {categories.length === 0 ? (
                  <div className="p-8 text-center text-sm text-stone-600">
                    Belum ada kategori.
                  </div>
                ) : (
                  categories.map((cat) => (
                    <Link
                      key={cat.id}
                      to={`/products?category_id=${cat.id}`}
                      className="flex items-center justify-between px-4 py-3.5 transition-colors hover:bg-stone-50"
                    >
                      <div className="min-w-0 pr-3">
                        <p className="truncate font-medium text-stone-900">{cat.name}</p>
                        <p className="truncate font-mono text-xs text-stone-500">/{cat.slug}</p>
                      </div>
                      <span className="shrink-0 rounded-full bg-stone-100 px-2.5 py-1 text-xs font-semibold tabular-nums text-stone-800">
                        {cat.product_count} produk
                      </span>
                    </Link>
                  ))
                )}
              </div>
            </section>
          </div>
        </>
      )}
    </div>
  );
}
