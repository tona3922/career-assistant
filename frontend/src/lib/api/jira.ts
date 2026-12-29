import { useQuery } from "@tanstack/react-query";

import { type ApiError, apiFetch } from "./client";
import type { components } from "./schema";

export type JiraTask = components["schemas"]["JiraTask"];
export type JiraTaskList = components["schemas"]["JiraTaskList"];

export function useJiraTasks() {
  return useQuery<JiraTaskList, ApiError>({
    queryKey: ["jira", "tasks"],
    queryFn: ({ signal }) => apiFetch("/api/jira/tasks", { signal }),
    // Each load is a request to Jira, so don't repeat it on every tab switch.
    staleTime: 60_000,
    // Repeating a request with a bad token could lock the Jira account.
    retry: false,
  });
}
