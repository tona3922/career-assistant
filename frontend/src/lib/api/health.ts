import { useQuery } from "@tanstack/react-query";

import { type ApiError, apiFetch } from "./client";
import type { components } from "./schema";

type HealthStatus = components["schemas"]["HealthStatus"];

export function useBackendHealth() {
  return useQuery<HealthStatus, ApiError>({
    queryKey: ["health", "ready"],
    queryFn: ({ signal }) =>
      apiFetch<HealthStatus>("/api/health/ready", { signal }),
    retry: false,
  });
}
