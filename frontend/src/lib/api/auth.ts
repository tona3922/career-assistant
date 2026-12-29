import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { ApiError, apiFetch } from "./client";
import type { components } from "./schema";

export type User = components["schemas"]["UserRead"];
export type Credentials = { email: string; password: string };

const currentUserKey = ["auth", "me"];

/** The signed-in user, or null when signed out. */
export function useCurrentUser() {
  return useQuery<User | null, ApiError>({
    queryKey: currentUserKey,
    queryFn: async ({ signal }) => {
      try {
        return await apiFetch<User>("/api/auth/me", { signal });
      } catch (error) {
        // Being signed out is a normal answer, not a failure.
        if (error instanceof ApiError && error.status === 401) return null;
        throw error;
      }
    },
  });
}

export function useLogin() {
  const queryClient = useQueryClient();
  return useMutation<User, ApiError, Credentials>({
    mutationFn: (credentials) =>
      apiFetch<User>("/api/auth/login", { method: "POST", json: credentials }),
    onSuccess: (user) => queryClient.setQueryData(currentUserKey, user),
  });
}

export function useLogout() {
  const queryClient = useQueryClient();
  return useMutation<void, ApiError>({
    mutationFn: () => apiFetch<void>("/api/auth/logout", { method: "POST" }),
    onSuccess: () => {
      queryClient.setQueryData(currentUserKey, null);
      // Drop everything else, so the next person to log in can't see it.
      queryClient.removeQueries({
        predicate: (query) => query.queryKey[0] !== currentUserKey[0],
      });
    },
  });
}
