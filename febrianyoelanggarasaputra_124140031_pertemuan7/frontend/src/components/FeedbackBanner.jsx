import { AlertCircle, CheckCircle2, X } from 'lucide-react';

export default function FeedbackBanner({ type = 'success', message, onDismiss }) {
  if (!message) return null;

  const isError = type === 'error';
  return (
    <div
      role={isError ? 'alert' : 'status'}
      className={`mb-6 flex items-start justify-between gap-3 rounded-xl border px-4 py-3 text-sm ${
        isError
          ? 'border-red-300 bg-red-50 text-red-900'
          : 'border-emerald-300 bg-emerald-50 text-emerald-950'
      }`}
    >
      <div className="flex items-start gap-2.5">
        {isError ? (
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-700" aria-hidden="true" />
        ) : (
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" aria-hidden="true" />
        )}
        <p className="font-medium">{message}</p>
      </div>
      {onDismiss && (
        <button
          type="button"
          onClick={onDismiss}
          aria-label="Tutup notifikasi"
          className="rounded p-1 hover:bg-black/5 focus-visible:outline-2 focus-visible:outline-emerald-700"
        >
          <X className="h-4 w-4" aria-hidden="true" />
        </button>
      )}
    </div>
  );
}
