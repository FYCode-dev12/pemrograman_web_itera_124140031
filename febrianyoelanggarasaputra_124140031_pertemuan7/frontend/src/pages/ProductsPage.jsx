import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Pencil, Plus, Search, Trash2 } from 'lucide-react';
import { api, formatRupiah } from '../services/api';
import FeedbackBanner from '../components/FeedbackBanner';

export default function ProductsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const selectedCategoryId = searchParams.get('category_id') || '';
  const [searchTerm, setSearchTerm] = useState(searchParams.get('search') || '');
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [feedback, setFeedback] = useState({ type: '', message: '' });
  const [confirmDeleteId, setConfirmDeleteId] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  const loadData = async (catId = selectedCategoryId, search = searchTerm) => {
    setLoading(true);
    try {
      const [prodRes, catRes] = await Promise.all([
        api.getProducts({ categoryId: catId, search }),
        api.getCategories(),
      ]);
      setProducts(prodRes.data || []);
      setCategories(catRes.data || []);
    } catch (err) {
      setFeedback({ type: 'error', message: err.message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData(selectedCategoryId, searchParams.get('search') || '');
  }, [selectedCategoryId, searchParams]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    const next = new URLSearchParams(searchParams);
    if (searchTerm.trim()) {
      next.set('search', searchTerm.trim());
    } else {
      next.delete('search');
    }
    setSearchParams(next);
  };

  const handleCategoryChange = (catId) => {
    const next = new URLSearchParams(searchParams);
    if (catId) {
      next.set('category_id', catId);
    } else {
      next.delete('category_id');
    }
    setSearchParams(next);
  };

  const handleDelete = async (id) => {
    setDeletingId(id);
    try {
      await api.deleteProduct(id);
      setConfirmDeleteId(null);
      setFeedback({ type: 'success', message: 'Produk berhasil dihapus dari katalog.' });
      await loadData(selectedCategoryId, searchParams.get('search') || '');
    } catch (err) {
      setFeedback({ type: 'error', message: err.message });
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-serif text-4xl tracking-tight text-stone-950">Katalog Produk</h1>
          <p className="mt-1.5 text-sm text-stone-600">
            Filter berdasarkan kategori atau cari nama/SKU produk.
          </p>
        </div>

        <Link
          to="/products/new"
          className="inline-flex items-center gap-2 rounded-lg bg-emerald-800 px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-emerald-900"
        >
          <Plus className="h-4 w-4" aria-hidden="true" />
          <span>Tambah Produk</span>
        </Link>
      </div>

      <FeedbackBanner
        type={feedback.type}
        message={feedback.message}
        onDismiss={() => setFeedback({ type: '', message: '' })}
      />

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-stone-200 bg-white p-4">
        <form onSubmit={handleSearchSubmit} className="flex flex-1 items-center gap-2 min-w-60">
          <label htmlFor="product-search" className="sr-only">
            Cari produk berdasarkan nama atau SKU
          </label>
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-stone-500"
              aria-hidden="true"
            />
            <input
              id="product-search"
              type="search"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Cari nama produk atau kode SKU..."
              className="w-full rounded-lg border border-stone-300 bg-stone-50 py-2 pl-9 pr-3 text-sm text-stone-900 placeholder:text-stone-500 focus:border-emerald-700 focus:bg-white focus:outline-none"
            />
          </div>
          <button
            type="submit"
            className="rounded-lg border border-stone-300 bg-white px-3.5 py-2 text-sm font-medium text-stone-800 hover:bg-stone-100"
          >
            Cari
          </button>
        </form>

        <div className="flex items-center gap-2">
          <label htmlFor="category-filter" className="text-xs font-medium text-stone-600">
            Kategori:
          </label>
          <select
            id="category-filter"
            value={selectedCategoryId}
            onChange={(e) => handleCategoryChange(e.target.value)}
            className="rounded-lg border border-stone-300 bg-white px-3 py-2 text-sm text-stone-900 focus:border-emerald-700 focus:outline-none"
          >
            <option value="">Semua Kategori</option>
            {categories.map((cat) => (
              <option key={cat.id} value={cat.id}>
                {cat.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-stone-200 bg-white">
        {loading ? (
          <div className="p-8 text-center text-sm text-stone-600">Memuat daftar produk...</div>
        ) : products.length === 0 ? (
          <div className="p-10 text-center">
            <p className="text-sm font-medium text-stone-800">
              Tidak ada produk yang sesuai dengan filter saat ini.
            </p>
            <div className="mt-3 flex justify-center gap-3">
              {(selectedCategoryId || searchParams.get('search')) && (
                <button
                  type="button"
                  onClick={() => {
                    setSearchTerm('');
                    setSearchParams({});
                  }}
                  className="rounded-lg border border-stone-300 px-3.5 py-2 text-sm font-medium text-stone-700 hover:bg-stone-100"
                >
                  Reset Filter
                </button>
              )}
              <Link
                to="/products/new"
                className="rounded-lg bg-emerald-800 px-3.5 py-2 text-sm font-semibold text-white hover:bg-emerald-900"
              >
                Tambah Produk
              </Link>
            </div>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-stone-200 bg-stone-50 text-xs font-semibold text-stone-600">
                <tr>
                  <th className="px-4 py-3">SKU</th>
                  <th className="px-4 py-3">Nama Produk</th>
                  <th className="px-4 py-3">Kategori</th>
                  <th className="px-4 py-3 text-right">Harga</th>
                  <th className="px-4 py-3 text-right">Stok</th>
                  <th className="px-4 py-3 text-right">Aksi</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-stone-100">
                {products.map((product) => (
                  <tr key={product.id} className="hover:bg-stone-50/70">
                    <td className="px-4 py-3.5 font-mono text-xs text-stone-600">
                      {product.sku}
                    </td>
                    <td className="px-4 py-3.5">
                      <Link
                        to={`/products/${product.id}`}
                        className="font-semibold text-stone-950 hover:text-emerald-800 hover:underline"
                      >
                        {product.name}
                      </Link>
                    </td>
                    <td className="px-4 py-3.5">
                      <button
                        type="button"
                        onClick={() => handleCategoryChange(String(product.category_id))}
                        className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-medium text-emerald-900 hover:bg-emerald-100"
                      >
                        {product.category?.name || '-'}
                      </button>
                    </td>
                    <td className="px-4 py-3.5 text-right font-medium tabular-nums text-stone-900">
                      {formatRupiah(product.price)}
                    </td>
                    <td className="px-4 py-3.5 text-right tabular-nums">
                      <span
                        className={
                          product.stock <= 5
                            ? 'font-semibold text-amber-800'
                            : 'text-stone-700'
                        }
                      >
                        {product.stock}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-right">
                      {confirmDeleteId === product.id ? (
                        <div className="inline-flex items-center gap-1.5">
                          <button
                            type="button"
                            disabled={deletingId === product.id}
                            onClick={() => handleDelete(product.id)}
                            className="rounded bg-red-700 px-2.5 py-1 text-xs font-semibold text-white hover:bg-red-800 disabled:opacity-50"
                          >
                            {deletingId === product.id ? 'Menghapus...' : 'Ya, Hapus'}
                          </button>
                          <button
                            type="button"
                            onClick={() => setConfirmDeleteId(null)}
                            className="rounded border border-stone-300 px-2 py-1 text-xs font-medium text-stone-700 hover:bg-stone-100"
                          >
                            Batal
                          </button>
                        </div>
                      ) : (
                        <div className="inline-flex items-center gap-1">
                          <Link
                            to={`/products/${product.id}/edit`}
                            aria-label={`Ubah ${product.name}`}
                            className="rounded-lg p-1.5 text-stone-600 hover:bg-stone-100 hover:text-stone-950"
                          >
                            <Pencil className="h-4 w-4" aria-hidden="true" />
                          </Link>
                          <button
                            type="button"
                            onClick={() => setConfirmDeleteId(product.id)}
                            aria-label={`Hapus ${product.name}`}
                            className="rounded-lg p-1.5 text-stone-600 hover:bg-red-50 hover:text-red-700"
                          >
                            <Trash2 className="h-4 w-4" aria-hidden="true" />
                          </button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
