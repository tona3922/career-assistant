"use client";

import {
  MutationCache,
  QueryCache,
  QueryClient,
  QueryClientProvider,
} from "@tanstack/react-query";
import { type ReactNode, useState } from "react";

import { setCurrentUser } from "@/lib/api/auth";
import { ApiError } from "@/lib/api/client";

function createQueryClient() {
  // If the session expires while the app is open, the next request fails with
  // this code. Marking the user signed out sends them to the login page.
  const onError = (error: Error) => {
    if (error instanceof ApiError && error.code === "not_authenticated") {
      setCurrentUser(queryClient, null);
    }
  };

  const queryClient: QueryClient = new QueryClient({
    queryCache: new QueryCache({ onError }),
    mutationCache: new MutationCache({ onError }),
    defaultOptions: {
      queries: {
        // Repeating a request the backend rejected (4xx) won't help.
        retry: (failures, error) =>
          failures < 1 && !(error instanceof ApiError && error.status < 500),
      },
    },
  });
  return queryClient;
}

export function Providers({ children }: { children: ReactNode }) {
  // useState, not a module variable: a module variable would be shared
  // between users when rendering on the server.
  const [queryClient] = useState(createQueryClient);
  return (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
}
