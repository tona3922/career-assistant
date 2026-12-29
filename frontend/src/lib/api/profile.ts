import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { ApiError, apiFetch } from "./client";
import type { components } from "./schema";

export type Profile = components["schemas"]["ProfileRead"];
export type ProfileInput = components["schemas"]["ProfileWrite"];
export type Experience = components["schemas"]["ExperienceRead"];
export type ExperienceInput = components["schemas"]["ExperienceWrite"];

const profileKey = ["profile"];
const experiencesKey = ["experiences"];

/** The career profile, or null when it hasn't been created yet. */
export function useProfile() {
  return useQuery<Profile | null, ApiError>({
    queryKey: profileKey,
    queryFn: async ({ signal }) => {
      try {
        return await apiFetch<Profile>("/api/profile", { signal });
      } catch (error) {
        if (error instanceof ApiError && error.status === 404) return null;
        throw error;
      }
    },
  });
}

export function useSaveProfile() {
  const queryClient = useQueryClient();
  return useMutation<Profile, ApiError, ProfileInput>({
    mutationFn: (json) =>
      apiFetch<Profile>("/api/profile", { method: "PUT", json }),
    onSuccess: (profile) => queryClient.setQueryData(profileKey, profile),
  });
}

export function useExperiences() {
  return useQuery<Experience[], ApiError>({
    queryKey: experiencesKey,
    queryFn: ({ signal }) =>
      apiFetch<Experience[]>("/api/profile/experiences", { signal }),
  });
}

/** Add an experience, or update the one with this ID. */
export function useSaveExperience(id?: string) {
  const queryClient = useQueryClient();
  return useMutation<Experience, ApiError, ExperienceInput>({
    mutationFn: (json) =>
      id
        ? apiFetch(`/api/profile/experiences/${id}`, { method: "PUT", json })
        : apiFetch("/api/profile/experiences", { method: "POST", json }),
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: experiencesKey }),
  });
}

export function useDeleteExperience(id: string) {
  const queryClient = useQueryClient();
  return useMutation<void, ApiError>({
    mutationFn: () =>
      apiFetch(`/api/profile/experiences/${id}`, { method: "DELETE" }),
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: experiencesKey }),
  });
}
