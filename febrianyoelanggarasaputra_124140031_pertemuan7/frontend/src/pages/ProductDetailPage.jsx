import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Pencil, Trash2 } from 'lucide-react';
import { api, formatRupiah } from '../services/api';
import FeedbackBanner from '../components/FeedbackBanner';

export default function ProductDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [confirmingDelete, setConfirmingDelete] = useState(false);

  useEffect(() => {
    const fetchProduct = async () => {
      setLoading(true);
      setError('');
      try {
        const res = await api.getProduct(id);
        setProduct(res.data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    fetchProduct();
  }, [id]);

  const handleDelete = async () => {
    try {
      await api.deleteProduct(id);
      navigate('/products');
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) {
    return <div className="py-12 text-sm text-stone-600">Memuat detail produk...</div>;
  }

  if (error || !product) {
    return (
      <div className="space-y-4">
        <FeedbackBanner type="error" message={error || 'Produk tidak ditemukan.'} />
        <Link
          to="/products"
          className="inline-flex items-center gap-2 text-sm font-medium text-emerald-800 hover:underline"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          <span>Kembali ke katalog</span>
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <Link
        to="/products"
        className="inline-flex items-center gap-2 text-sm font-medium text-stone-600 hover:text-stone-950"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        <span>Kembali ke katalog produk</span>
      </Link>

      <div className="overflow-hidden rounded-2xl border border-stone-200 bg-white p-6 sm:p-8">
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-stone-200 pb-6">
          <div>
            <span className="inline-flex rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-900">
              {product.category?.name}
            </span>
            <h1 className="mt-3 font-serif text-3xl tracking-tight text-stone-950 sm:text-4xl">
              {product.name}
            </h1>
            <p className="mt-1 font-mono text-xs text-stone-500">SKU: {product.sku}</p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              to={`/products/${product.id}/edit`}
              className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3.5 py-2 text-sm font-medium text-stone-800 hover:bg-stone-100"
            >
              <Pencil className="h-4 w-4" aria-hidden="true" />
              <span>Edit</span>
            </Link>

            {confirmingDelete ? (
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={handleDelete}
                  className="rounded-lg bg-red-700 px-3 py-2 text-sm font-semibold text-white hover:bg-red-800"
                >
                  Konfirmasi Hapus
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmingDelete(false)}
                  className="rounded-lg border border-stone-300 px-3 py-2 text-sm text-stone-700 hover:bg-stone-100"
                >
                  Batal
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setConfirmingDelete(true)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-red-200 bg-red-50 px-3.5 py-2 text-sm font-medium text-red-800 hover:bg-red-100"
              >
                <Trash2 className="h-4 w-4" aria-hidden="true" />
                <span>Hapus</span>
              </button>
            )}
          </div>
        </div>

        <dl className="mt-6 grid gap-6 sm:grid-cols-2">
          <div>
            <dt className="text-xs font-medium text-stone-500">Harga Satuan</dt>
            <dd className="mt-1 text-2xl font-bold tabular-nums text-emerald-900">
              {formatRupiah(product.price)}
            </dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-stone-500">Stok Tersedia</dt>
            <dd className="mt-1 text-2xl font-bold tabular-nums text-stone-950">
              {product.stock} unit
            </dd>
          </div>
          <div className="sm:col-span-2">
            <dt className="text-xs font-medium text-stone-500">Deskripsi</dt>
            <dd className="mt-1.5 leading-relaxed text-stone-700">
              {product.description || 'Tidak ada deskripsi tambahan untuk produk ini.'}
            </dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-stone-500">Relasi Kategori</dt>
            <dd className="mt-1 text-sm text-stone-800">
              <Link
                to={`/products?category_id=${product.category_id}`}
                className="font-medium text-emerald-800 hover:underline"
              >
                {product.category?.name} (/{product.category?.slug})
              </Link>
            </dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-stone-500">Terakhir Diperbarui</dt>
            <dd className="mt-1 text-sm tabular-nums text-stone-700">
              {new Date(product.updated_at).toLocaleString('id-ID')}
            </dd>
          </div>
        </dl>
      </div>
    </div>
  );
}
