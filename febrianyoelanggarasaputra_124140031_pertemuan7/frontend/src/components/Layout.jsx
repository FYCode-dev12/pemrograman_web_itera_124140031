import Navbar from './Navbar';

export default function Layout({ children }) {
  return (
    <div className="min-h-screen bg-stone-50 text-stone-900 flex flex-col">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6">
        {children}
      </main>
      <footer className="border-t border-stone-200 bg-white py-5 text-xs text-stone-600">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 sm:px-6">
          <p>Tugas PAW Pertemuan 7 — Febrian Yoel Anggara Saputra (124140031)</p>
          <p>Pyramid REST API · PostgreSQL · SQLAlchemy · Marshmallow · React</p>
        </div>
      </footer>
    </div>
  );
}
