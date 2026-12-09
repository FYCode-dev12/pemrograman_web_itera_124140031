const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:6543/api/v1';

async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  const payload = await response.json().catch(() => null);

  if (!response.ok) {
    const error = new Error(
      payload?.message || `Permintaan gagal dengan status HTTP ${response.status}.`
    );
    error.status = response.status;
    error.fieldErrors = payload?.errors || {};
    throw error;
  }

  return payload;
}

export const formatRupiah = (amount) =>
  new Intl.NumberFormat('id-ID', {
    style: 'currency',
    currency: 'IDR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(Number(amount || 0));

export const api = {
  getCategories: (search = '') => {
    const query = search ? `?search=${encodeURIComponent(search)}` : '';
    return request(`/categories${query}`);
  },
  getCategory: (id) => request(`/categories/${id}`),
  createCategory: (data) =>
    request('/categories', { method: 'POST', body: JSON.stringify(data) }),
  updateCategory: (id, data) =>
    request(`/categories/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteCategory: (id) => request(`/categories/${id}`, { method: 'DELETE' }),

  getProducts: ({ categoryId = '', search = '' } = {}) => {
    const params = new URLSearchParams();
    if (categoryId) params.set('category_id', categoryId);
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/products${qs ? `?${qs}` : ''}`);
  },
  getProduct: (id) => request(`/products/${id}`),
  createProduct: (data) =>
    request('/products', { method: 'POST', body: JSON.stringify(data) }),
  updateProduct: (id, data) =>
    request(`/products/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteProduct: (id) => request(`/products/${id}`, { method: 'DELETE' }),
};
