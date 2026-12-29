"use client";

import { useRouter } from "next/navigation";
import { type ReactNode, useEffect } from "react";

import { AppHeader } from "@/components/app-header";
import { LoadError } from "@/components/load-error";
import { Skeleton } from "@/components/ui/skeleton";
import { useCurrentUser } from "@/lib/api/auth";

/**
 * Every page in this folder needs a signed-in user. This redirect is only for
 * convenience: the backend checks the session on every protected request.
 */
export default function SignedInLayout({ children }: { children: ReactNode }) {
  const router = useRouter();
  const { data: user, error, refetch } = useCurrentUser();

  useEffect(() => {
    if (user === null) router.replace("/login");
  }, [user, router]);

  return (
    <>
      {user && <AppHeader user={user} />}
      <main className="mx-auto max-w-3xl space-y-6 px-4 py-8">
        {user ? (
          children
        ) : error ? (
          <LoadError
            title="Couldn't load the app"
            message={error.message}
            onRetry={() => void refetch()}
          />
        ) : (
          <div role="status" aria-label="Loading" className="space-y-4">
            <Skeleton className="h-8 w-48" />
            <Skeleton className="h-40 w-full" />
          </div>
        )}
      </main>
    </>
  );
}
