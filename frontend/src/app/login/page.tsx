"use client";

import { useRouter } from "next/navigation";
import { type FormEvent, useEffect } from "react";

import { useCurrentUser, useLogin } from "@/lib/api/auth";

const inputClass =
  "mt-1 block w-full rounded border border-slate-300 bg-white px-3 py-2";

export default function LoginPage() {
  const router = useRouter();
  const { data: user } = useCurrentUser();
  const login = useLogin();

  // Runs after a successful login, and when already signed in.
  useEffect(() => {
    if (user) router.replace("/");
  }, [user, router]);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    login.mutate({
      email: String(form.get("email")),
      password: String(form.get("password")),
    });
  }

  return (
    <main className="mx-auto max-w-sm px-6 py-24">
      <h1 className="text-2xl font-semibold">Log in</h1>
      {/* method="post" keeps the password out of the URL if the form is
          submitted before JavaScript has loaded. */}
      <form method="post" onSubmit={handleSubmit} className="mt-6 space-y-4">
        <label className="block text-sm font-medium">
          Email
          <input
            name="email"
            type="email"
            autoComplete="username"
            required
            className={inputClass}
          />
        </label>
        <label className="block text-sm font-medium">
          Password
          <input
            name="password"
            type="password"
            autoComplete="current-password"
            required
            maxLength={128}
            className={inputClass}
          />
        </label>
        {login.error && (
          <p role="alert" className="text-sm text-red-700">
            {login.error.message}
          </p>
        )}
        <button
          type="submit"
          disabled={login.isPending}
          className="w-full rounded bg-slate-900 px-3 py-2 text-white hover:bg-slate-700 disabled:opacity-50"
        >
          {login.isPending ? "Logging in…" : "Log in"}
        </button>
      </form>
    </main>
  );
}
