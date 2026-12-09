import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Save } from 'lucide-react';
import { api } from '../services/api';
import FeedbackBanner from '../components/FeedbackBanner';

export default function ProductFormPage() {
  const { id } = useParams();
  const isEditing = Boolean(id);
  const navigate = useNavigate();

  const [categories, setCategories] = useState([]);
  const [form, setForm] = useState({
    category_id: '',
    name: '',
    sku: '',
    price: '',
    stock: '0',
    description: '',
  });
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [fieldErrors, setFieldErrors] = useState({});

  useEffect(() => {
    const loadInitial = async () => {
      setLoading(true);
      try {
        const catRes = await api.getCategories();
        const catList = catRes.data || [];
        setCategories(catList);

        if (isEditing) {
          const prodRes = await api.getProduct(id);
          const item = prodRes.data;
          setForm({
            category_id: String(item.category_id),
            name: item.name,
            sku: item.sku,
            price: String(item.price),
            stock: String(item.stock),
            description: item.description || '',
          });
        } else if (catList.length > 0) {
          setForm((prev) => ({ ...prev, category_id: String(catList[0].id) }));
        }
      } catch (err) {
        setErrorMessage(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadInitial();
  }, [id, isEditing]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
    if (fieldErrors[name]) {
      setFieldErrors((prev) => {
        const next = { ...prev };
        delete next[name];
        return next;
      });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setErrorMessage('');
    setFieldErrors({});

    const payload = {
      category_id: Number(form.category_id),
      name: form.name,
      sku: form.sku,
      price: Number(form.price),
      stock: Number(form.stock),
      description: form.description || null,
    };

    try {
      if (isEditing) {
        await api.updateProduct(id, payload);
        navigate(`/products/${id}`);
      } else {
        const res = await api.createProduct(payload);
        navigate(`/products/${res.data.id}`);
      }
    } catch (err) {
      setErrorMessage(err.message);
      setFieldErrors(err.fieldErrors || {});
    } finally {
      setSubmitting(false);
    }
  };

  const renderFieldError = (name) => {
    const msgs = fieldErrors[name];
    if (!msgs || msgs.length === 0) return null;
    return <p className="mt-1 text-xs font-medium text-red-700">{msgs.join(', ')}</p>;
  };

  if (loading) {
    return <div className="py-12 text-sm text-stone-600">Memuat formulir produk...</div>;
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <Link
        to="/products"
        className="inline-flex items-center gap-2 text-sm font-medium text-stone-600 hover:text-stone-950"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        <span>Kembali ke katalog</span>
      </Link>

      <div>
        <h1 className="font-serif text-4xl tracking-tight text-stone-950">
          {isEditing ? 'Perbarui Produk' : 'Tambah Produk Baru'}
        </h1>
        <p className="mt-1.5 text-sm text-stone-600">
          Data akan divalidasi oleh schema Marshmallow pada server sebelum disimpan ke PostgreSQL.
        </p>
      </div>

      <FeedbackBanner
        type="error"
        message={errorMessage}
        onDismiss={() => setErrorMessage('')}
      />

      {categories.length === 0 ? (
        <div className="rounded-xl border border-amber-300 bg-amber-50 p-5 text-sm text-amber-950">
          Belum ada kategori tersedia.{' '}
          <Link to="/categories" className="font-semibold underline">
            Buat kategori terlebih dahulu
          </Link>{' '}
          sebelum menambahkan produk.
        </div>
      ) : (
        <form
          onSubmit={handleSubmit}
          className="space-y-5 rounded-2xl border border-stone-200 bg-white p-6 sm:p-8"
        >
          <div>
            <label htmlFor="category_id" className="block text-sm font-semibold text-stone-800">
              Kategori Produk
            </label>
            <select
              id="category_id"
              name="category_id"
              required
              value={form.category_id}
              onChange={handleChange}
              className="mt-1.5 w-full rounded-lg border border-stone-300 bg-white px-3 py-2.5 text-sm text-stone-900 focus:border-emerald-700 focus:outline-none"
            >
              {categories.map((cat) => (
                <option key={cat.id} value={cat.id}>
                  {cat.name}
                </option>
              ))}
            </select>
            {renderFieldError('category_id')}
          </div>

          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label htmlFor="name" className="block text-sm font-semibold text-stone-800">
                Nama Produk
              </label>
              <input
                id="name"
                name="name"
                type="text"
                required
                value={form.name}
                onChange={handleChange}
                placeholder="Contoh: Keyboard Mekanikal K2"
                className="mt-1.5 w-full rounded-lg border border-stone-300 px-3 py-2.5 text-sm text-stone-900 focus:border-emerald-700 focus:outline-none"
              />
              {renderFieldError('name')}
            </div>

            <div>
              <label htmlFor="sku" className="block text-sm font-semibold text-stone-800">
                Kode SKU
              </label>
              <input
                id="sku"
                name="sku"
                type="text"
                required
                value={form.sku}
                onChange={handleChange}
                placeholder="ELK-K2-001"
                className="mt-1.5 w-full rounded-lg border border-stone-300 px-3 py-2.5 font-mono text-sm uppercase text-stone-900 focus:border-emerald-700 focus:outline-none"
              />
              {renderFieldError('sku')}
            </div>
          </div>

          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label htmlFor="price" className="block text-sm font-semibold text-stone-800">
                Harga (IDR)
              </label>
              <input
                id="price"
                name="price"
                type="number"
                min="1"
                step="any"
                required
                value={form.price}
                onChange={handleChange}
                placeholder="1450000"
                className="mt-1.5 w-full rounded-lg border border-stone-300 px-3 py-2.5 text-sm tabular-nums text-stone-900 focus:border-emerald-700 focus:outline-none"
              />
              {renderFieldError('price')}
            </div>

            <div>
              <label htmlFor="stock" className="block text-sm font-semibold text-stone-800">
                Stok
              </label>
              <input
                id="stock"
                name="stock"
                type="number"
                min="0"
                required
                value={form.stock}
                onChange={handleChange}
                className="mt-1.5 w-full rounded-lg border border-stone-300 px-3 py-2.5 text-sm tabular-nums text-stone-900 focus:border-emerald-700 focus:outline-none"
              />
              {renderFieldError('stock')}
            </div>
          </div>

          <div>
            <label htmlFor="description" className="block text-sm font-semibold text-stone-800">
              Deskripsi (Opsional)
            </label>
            <textarea
              id="description"
              name="description"
              rows={4}
              value={form.description}
              onChange={handleChange}
              placeholder="Spesifikasi singkat produk..."
              className="mt-1.5 w-full rounded-lg border border-stone-300 px-3 py-2.5 text-sm text-stone-900 focus:border-emerald-700 focus:outline-none"
            />
            {renderFieldError('description')}
          </div>

          <div className="flex items-center justify-end gap-3 border-t border-stone-200 pt-5">
            <Link
              to="/products"
              className="rounded-lg border border-stone-300 px-4 py-2.5 text-sm font-medium text-stone-700 hover:bg-stone-100"
            >
              Batal
            </Link>
            <button
              type="submit"
              disabled={submitting}
              className="inline-flex items-center gap-2 rounded-lg bg-emerald-800 px-4 py-2.5 text-sm font-semibold text-white hover:bg-emerald-900 disabled:opacity-50"
            >
              <Save className="h-4 w-4" aria-hidden="true" />
              <span>{submitting ? 'Menyimpan...' : isEditing ? 'Simpan Perubahan' : 'Simpan Produk'}</span>
            </button>
          </div>
        </form>
      )}
    </div>
  );
}
