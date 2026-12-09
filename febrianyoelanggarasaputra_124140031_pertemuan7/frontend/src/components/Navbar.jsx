import { NavLink } from 'react-router-dom';
import { FolderTree, LayoutDashboard, Package, Plus } from 'lucide-react';

const navLinkClass = ({ isActive }) =>
  `inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-700 ${
    isActive
      ? 'bg-emerald-950 text-white'
      : 'text-stone-700 hover:bg-stone-200/70 hover:text-stone-950'
  }`;

export default function Navbar() {
  return (
    <header className="sticky top-0 z-30 border-b border-stone-200 bg-stone-50/90 backdrop-blur-sm">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-3.5 sm:px-6">
        <div className="flex items-center gap-6">
          <NavLink
            to="/"
            className="flex items-center gap-2.5 text-stone-950 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-emerald-700"
          >
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-800 text-white">
              <Package className="h-4 w-4" aria-hidden="true" />
            </span>
            <span className="text-base font-bold tracking-tight">KatalogNiaga</span>
          </NavLink>

          <nav aria-label="Navigasi utama" className="flex items-center gap-1">
            <NavLink to="/" end className={navLinkClass}>
              <LayoutDashboard className="h-4 w-4" aria-hidden="true" />
              <span>Ringkasan</span>
            </NavLink>
            <NavLink to="/products" className={navLinkClass}>
              <Package className="h-4 w-4" aria-hidden="true" />
              <span>Produk</span>
            </NavLink>
            <NavLink to="/categories" className={navLinkClass}>
              <FolderTree className="h-4 w-4" aria-hidden="true" />
              <span>Kategori</span>
            </NavLink>
          </nav>
        </div>

        <NavLink
          to="/products/new"
          className="inline-flex items-center gap-2 rounded-lg bg-emerald-800 px-3.5 py-2 text-sm font-semibold text-white transition-colors hover:bg-emerald-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-700"
        >
          <Plus className="h-4 w-4" aria-hidden="true" />
          <span>Tambah Produk</span>
        </NavLink>
      </div>
    </header>
  );
}
