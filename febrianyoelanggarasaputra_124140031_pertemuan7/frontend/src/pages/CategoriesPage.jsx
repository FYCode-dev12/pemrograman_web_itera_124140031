import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Pencil, Plus, Save, Trash2, X } from 'lucide-react';
import { api } from '../services/api';
import FeedbackBanner from '../components/FeedbackBanner';

const emptyForm = { name: '', slug: '', description: '' };

export default function CategoriesPage() {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState(emptyForm);
  const [editingId, setEditingId] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState({ type: '', message: '' });
  const [fieldErrors, setFieldErrors] = useState({});
  const [confirmDeleteId, setConfirmDeleteId] = useState(null);

  const loadCategories = async () => {
    setLoading(true);
    try {
      const res = await api.getCategories();
      setCategories(res.data || []);
    } catch (err) {
      setFeedback({ type: 'error', message: err.message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCategories();
  }, []);

  const startEdit = (cat) => {
    setEditingId(cat.id);
    setForm({
      name: cat.name,
      slug: cat.slug,
      description: cat.description || '',
    });
    setFieldErrors({});
    setFeedback({ type: '', message: '' });
  };

  const resetForm = () => {
    setEditingId(null);
    setForm(emptyForm);
    setFieldErrors({});
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setFieldErrors({});
    setFeedback({ type: '', message: '' });

    const payload = {
      name: form.name,
      slug: form.slug.trim() || null,
      description: form.description.trim() || null,
    };

    try {
      if (editingId) {
        await api.updateCategory(editingId, payload);
        setFeedback({ type: 'success', message: 'Kategori berhasil diperbarui.' });
      } else {
        await api.createCategory(payload);
        setFeedback({ type: 'success', message: 'Kategori baru berhasil ditambahkan.' });
      }
      resetForm();
      await loadCategories();
    } catch (err) {
      setFeedback({ type: 'error', message: err.message });
      setFieldErrors(err.fieldErrors || {});
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id) => {
    setFeedback({ type: '', message: '' });
    try {
      await api.deleteCategory(id);
      setConfirmDeleteId(null);
      if (editingId === id) resetForm();
      setFeedback({ type: 'success', message: 'Kategori berhasil dihapus.' });
      await loadCategories();
    } catch (err) {
      setConfirmDeleteId(null);
      setFeedback({ type: 'error', message: err.message });
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-serif text-4xl tracking-tight text-stone-950">Manajemen Kategori</h1>
        <p className="mt-1.5 text-sm text-stone-600">
          Setiap produk terhubung ke satu kategori aktif. Kategori dengan produk aktif dilindungi dari penghapusan.
        </p>
      </div>

      <FeedbackBanner
        type={feedback.type}
        message={feedback.message}
        onDismiss={() => setFeedback({ type: '', message: '' })}
      />

      <div className="grid gap-8 lg:grid-cols-5">
        <form
          onSubmit={handleSubmit}
          className="h-fit space-y-4 rounded-2xl border border-stone-200 bg-white p-6 lg:col-span-2"
        >
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-stone-950">
              {editingId ? 'Edit Kategori' : 'Tambah Kategori'}
            </h2>
            {editingId && (
              <button
                type="button"
                onClick={resetForm}
                className="inline-flex items-center gap-1 text-xs font-medium text-stone-600 hover:text-stone-950"
              >
                <X className="h-3.5 w-3.5" aria-hidden="true" />
                <span>Batal Edit</span>
              </button>
            )}
          </div>

          <div>
            <label htmlFor="cat-name" className="block text-sm font-semibold text-stone-800">
              Nama Kategori
            </label>
            <input
              id="cat-name"
              type="text"
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              placeholder="Contoh: Perangkat Audio"
              className="mt-1.5 w-full rounded-lg border border-stone-300 px-3 py-2 text-sm text-stone-900 focus:border-emerald-700 focus:outline-none"
            />
            {fieldErrors.name && (
              <p className="mt-1 text-xs font-medium text-red-700">{fieldErrors.name.join(', ')}</p>
            )}
          </div>

          <div>
            <label htmlFor="cat-slug" className="block text-sm font-semibold text-stone-800">
              Slug URL (Opsional)
            </label>
            <input
              id="cat-slug"
              type="text"
              value={form.slug}
              onChange={(e) => setForm({ ...form, slug: e.target.value })}
              placeholder="Otomatis dari nama jika dikosongkan"
              className="mt-1.5 w-full rounded-lg border border-stone-300 px-3 py-2 font-mono text-sm text-stone-900 focus:border-emerald-700 focus:outline-none"
            />
            {fieldErrors.slug && (
              <p className="mt-1 text-xs font-medium text-red-700">{fieldErrors.slug.join(', ')}</p>
            )}
          </div>

          <div>
            <label htmlFor="cat-desc" className="block text-sm font-semibold text-stone-800">
              Deskripsi
            </label>
            <textarea
              id="cat-desc"
              rows={3}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              placeholder="Keterangan singkat kelompok produk..."
              className="mt-1.5 w-full rounded-lg border border-stone-300 px-3 py-2 text-sm text-stone-900 focus:border-emerald-700 focus:outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-emerald-800 px-4 py-2.5 text-sm font-semibold text-white hover:bg-emerald-900 disabled:opacity-50"
          >
            {editingId ? (
              <Save className="h-4 w-4" aria-hidden="true" />
            ) : (
              <Plus className="h-4 w-4" aria-hidden="true" />
            )}
            <span>
              {submitting ? 'Menyimpan...' : editingId ? 'Simpan Perubahan' : 'Buat Kategori'}
            </span>
          </button>
        </form>

        <div className="overflow-hidden rounded-2xl border border-stone-200 bg-white lg:col-span-3">
          {loading ? (
            <div className="p-8 text-center text-sm text-stone-600">Memuat daftar kategori...</div>
          ) : categories.length === 0 ? (
            <div className="p-8 text-center text-sm text-stone-600">Belum ada kategori terdaftar.</div>
          ) : (
            <ul className="divide-y divide-stone-100">
              {categories.map((cat) => (
                <li key={cat.id} className="flex flex-wrap items-start justify-between gap-4 p-5">
                  <div className="min-w-0 flex-1 space-y-1">
                    <div className="flex flex-wrap items-center gap-2.5">
                      <h3 className="font-semibold text-stone-950">{cat.name}</h3>
                      <span className="font-mono text-xs text-stone-500">/{cat.slug}</span>
                      <Link
                        to={`/products?category_id=${cat.id}`}
                        className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-medium tabular-nums text-emerald-900 hover:bg-emerald-100"
                      >
                        {cat.product_count} produk
                      </Link>
                    </div>
                    {cat.description && (
                      <p className="text-sm text-stone-600">{cat.description}</p>
                    )}
                  </div>

                  <div className="flex shrink-0 items-center gap-1">
                    {confirmDeleteId === cat.id ? (
                      <div className="inline-flex items-center gap-1.5">
                        <button
                          type="button"
                          onClick={() => handleDelete(cat.id)}
                          className="rounded bg-red-700 px-2.5 py-1 text-xs font-semibold text-white hover:bg-red-800"
                        >
                          Ya, Hapus
                        </button>
                        <button
                          type="button"
                          onClick={() => setConfirmDeleteId(null)}
                          className="rounded border border-stone-300 px-2 py-1 text-xs text-stone-700 hover:bg-stone-100"
                        >
                          Batal
                        </button>
                      </div>
                    ) : (
                      <>
                        <button
                          type="button"
                          onClick={() => startEdit(cat)}
                          aria-label={`Ubah kategori ${cat.name}`}
                          className="rounded-lg p-1.5 text-stone-600 hover:bg-stone-100 hover:text-stone-950"
                        >
                          <Pencil className="h-4 w-4" aria-hidden="true" />
                        </button>
                        <button
                          type="button"
                          onClick={() => setConfirmDeleteId(cat.id)}
                          aria-label={`Hapus kategori ${cat.name}`}
                          className="rounded-lg p-1.5 text-stone-600 hover:bg-red-50 hover:text-red-700"
                        >
                          <Trash2 className="h-4 w-4" aria-hidden="true" />
                        </button>
                      </>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
