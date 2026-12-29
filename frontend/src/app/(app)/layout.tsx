"use client";

import { useRouter } from "next/navigation";
import { type ReactNode, useEffect } from "react";

import { useCurrentUser, useLogout } from "@/lib/api/auth";

/**
 * Every page in this folder needs a signed-in user. This redirect is only for
 * convenience: the backend checks the session on every protected request.
 */
export default function SignedInLayout({ children }: { children: ReactNode }) {
  const router = useRouter();
  const { data: user, error, refetch } = useCurrentUser();
  const logout = useLogout();

  useEffect(() => {
    if (user === null) router.replace("/login");
  }, [user, router]);

  if (!user) {
    return (
      <main className="mx-auto max-w-2xl px-6 py-16">
        {error ? (
          <div role="alert" className="space-y-3">
            <p className="text-red-700">{error.message}</p>
            <button
              type="button"
              onClick={() => void refetch()}
              className="rounded border border-slate-300 bg-white px-3 py-1 text-sm hover:bg-slate-100"
            >
              Try again
            </button>
          </div>
        ) : (
          <p role="status">Loading…</p>
        )}
      </main>
    );
  }

  return (
    <>
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-2xl items-center justify-end gap-4 px-6 py-3 text-sm">
          {logout.error && (
            <p role="alert" className="text-red-700">
              {logout.error.message}
            </p>
          )}
          <span className="text-slate-600">{user.email}</span>
          <button
            type="button"
            onClick={() => logout.mutate()}
            disabled={logout.isPending}
            className="rounded border border-slate-300 px-3 py-1 hover:bg-slate-100 disabled:opacity-50"
          >
            Log out
          </button>
        </div>
      </header>
      {children}
    </>
  );
}
