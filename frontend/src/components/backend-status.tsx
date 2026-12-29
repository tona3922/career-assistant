"use client";

import { useBackendHealth } from "@/lib/api/health";

export function BackendStatus() {
  const { isPending, isFetching, error, refetch } = useBackendHealth();

  let message = "Backend and database are connected.";
  if (isPending) message = "Checking the backend…";
  else if (error) message = error.message;

  return (
    <section className="flex items-center justify-between gap-4 rounded-lg border border-slate-200 bg-white p-4">
      <p role="status" className={error ? "text-red-700" : undefined}>
        {message}
      </p>
      <button
        type="button"
        onClick={() => void refetch()}
        disabled={isFetching}
        className="rounded border border-slate-300 px-3 py-1 text-sm hover:bg-slate-100 disabled:opacity-50"
      >
        Check again
      </button>
    </section>
  );
}
