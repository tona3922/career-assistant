import {
  type QueryClient,
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";

import { type ApiError, apiFetch } from "./client";
import type { components } from "./schema";

export type Assessment = components["schemas"]["AssessmentRead"];
export type AssessmentInput = components["schemas"]["AssessmentWrite"];
export type Skill = components["schemas"]["SkillRead"];
export type SkillWithLevel = components["schemas"]["SkillWithLevel"];
export type SkillWithHistory = components["schemas"]["SkillWithHistory"];
export type SkillInput = components["schemas"]["SkillWrite"];
export type NewSkillInput = components["schemas"]["SkillCreate"];

const listKey = ["skills", "list"];
const detailKey = (id: string) => ["skills", "detail", id];

export function useSkills({ archived }: { archived: boolean }) {
  return useQuery<SkillWithLevel[], ApiError>({
    queryKey: [...listKey, { archived }],
    queryFn: ({ signal }) =>
      apiFetch(`/api/skills?archived=${archived}`, { signal }),
  });
}

export function useSkill(id: string) {
  return useQuery<SkillWithHistory, ApiError>({
    queryKey: detailKey(id),
    queryFn: ({ signal }) => apiFetch(`/api/skills/${id}`, { signal }),
  });
}

function refreshSkill(queryClient: QueryClient, id: string) {
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: listKey }),
    queryClient.invalidateQueries({ queryKey: detailKey(id) }),
  ]);
}

export function useCreateSkill() {
  const queryClient = useQueryClient();
  return useMutation<SkillWithLevel, ApiError, NewSkillInput>({
    mutationFn: (json) => apiFetch("/api/skills", { method: "POST", json }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: listKey }),
  });
}

export function useUpdateSkill(id: string) {
  const queryClient = useQueryClient();
  return useMutation<Skill, ApiError, SkillInput>({
    mutationFn: (json) => apiFetch(`/api/skills/${id}`, { method: "PUT", json }),
    onSuccess: () => refreshSkill(queryClient, id),
  });
}

export function useAssessSkill(id: string) {
  const queryClient = useQueryClient();
  return useMutation<Assessment, ApiError, AssessmentInput>({
    mutationFn: (json) =>
      apiFetch(`/api/skills/${id}/assessments`, { method: "POST", json }),
    onSuccess: () => refreshSkill(queryClient, id),
  });
}

export function useSetSkillArchived(id: string) {
  const queryClient = useQueryClient();
  return useMutation<Skill, ApiError, boolean>({
    mutationFn: (archived) =>
      apiFetch(`/api/skills/${id}/${archived ? "archive" : "restore"}`, {
        method: "POST",
      }),
    onSuccess: () => refreshSkill(queryClient, id),
  });
}

export function useDeleteSkill(id: string) {
  const queryClient = useQueryClient();
  return useMutation<void, ApiError>({
    mutationFn: () => apiFetch(`/api/skills/${id}`, { method: "DELETE" }),
    // Only the list: refetching the deleted skill would fail.
    onSuccess: () => queryClient.invalidateQueries({ queryKey: listKey }),
  });
}
