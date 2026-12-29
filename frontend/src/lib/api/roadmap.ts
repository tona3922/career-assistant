import {
  type QueryClient,
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";

import { type ApiError, apiFetch } from "./client";
import type { components } from "./schema";

export type Goal = components["schemas"]["GoalRead"];
export type GoalWithProgress = components["schemas"]["GoalWithProgress"];
export type GoalDetail = components["schemas"]["GoalDetail"];
export type GoalInput = components["schemas"]["GoalWrite"];
export type GoalStatus = Goal["status"];
export type Progress = components["schemas"]["ProgressRead"];
export type SkillTarget = components["schemas"]["SkillTargetRead"];
export type Milestone = components["schemas"]["MilestoneRead"];
export type MilestoneWithActivities =
  components["schemas"]["MilestoneWithActivities"];
export type MilestoneInput = components["schemas"]["MilestoneWrite"];
export type Activity = components["schemas"]["ActivityRead"];
export type ActivityInput = components["schemas"]["ActivityWrite"];
export type ActivityStatus = Activity["status"];

const listKey = ["goals", "list"];
const detailKey = (id: string) => ["goals", "detail", id];

export function useGoals() {
  return useQuery<GoalWithProgress[], ApiError>({
    queryKey: listKey,
    queryFn: ({ signal }) => apiFetch("/api/goals", { signal }),
  });
}

export function useGoal(id: string) {
  return useQuery<GoalDetail, ApiError>({
    queryKey: detailKey(id),
    queryFn: ({ signal }) => apiFetch(`/api/goals/${id}`, { signal }),
  });
}

function refreshGoal(queryClient: QueryClient, id: string) {
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: listKey }),
    queryClient.invalidateQueries({ queryKey: detailKey(id) }),
  ]);
}

/** A change inside a goal. Progress may change too, so all of it is reloaded. */
function useGoalChange<Result, Input = void>(
  goalId: string,
  mutationFn: (input: Input) => Promise<Result>,
) {
  const queryClient = useQueryClient();
  return useMutation<Result, ApiError, Input>({
    mutationFn,
    onSuccess: () => refreshGoal(queryClient, goalId),
  });
}

export function useCreateGoal() {
  const queryClient = useQueryClient();
  return useMutation<Goal, ApiError, GoalInput>({
    mutationFn: (json) => apiFetch("/api/goals", { method: "POST", json }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: listKey }),
  });
}

export function useUpdateGoal(id: string) {
  return useGoalChange<Goal, GoalInput>(id, (json) =>
    apiFetch(`/api/goals/${id}`, { method: "PUT", json }),
  );
}

export function useDeleteGoal(id: string) {
  const queryClient = useQueryClient();
  return useMutation<void, ApiError>({
    mutationFn: () => apiFetch(`/api/goals/${id}`, { method: "DELETE" }),
    // Only the list: refetching the deleted goal would fail.
    onSuccess: () => queryClient.invalidateQueries({ queryKey: listKey }),
  });
}

export function useSetSkillTarget(goalId: string) {
  return useGoalChange<SkillTarget, { skillId: string; level: number }>(
    goalId,
    ({ skillId, level }) =>
      apiFetch(`/api/goals/${goalId}/skills/${skillId}`, {
        method: "PUT",
        json: { target_level: level },
      }),
  );
}

export function useRemoveSkillTarget(goalId: string, skillId: string) {
  return useGoalChange<void>(goalId, () =>
    apiFetch(`/api/goals/${goalId}/skills/${skillId}`, { method: "DELETE" }),
  );
}

/** Adds a milestone, or updates the one with the given ID. */
export function useSaveMilestone(goalId: string, id?: string) {
  return useGoalChange<Milestone, MilestoneInput>(goalId, (json) =>
    id
      ? apiFetch(`/api/milestones/${id}`, { method: "PUT", json })
      : apiFetch(`/api/goals/${goalId}/milestones`, { method: "POST", json }),
  );
}

export function useDeleteMilestone(goalId: string, id: string) {
  return useGoalChange<void>(goalId, () =>
    apiFetch(`/api/milestones/${id}`, { method: "DELETE" }),
  );
}

/** Adds an activity to a milestone, or updates the one with the given ID. */
export function useSaveActivity(
  goalId: string,
  milestoneId: string,
  id?: string,
) {
  return useGoalChange<Activity, ActivityInput>(goalId, (json) =>
    id
      ? apiFetch(`/api/activities/${id}`, { method: "PUT", json })
      : apiFetch(`/api/milestones/${milestoneId}/activities`, {
          method: "POST",
          json,
        }),
  );
}

export function useSetActivityStatus(goalId: string, id: string) {
  return useGoalChange<Activity, ActivityStatus>(goalId, (status) =>
    apiFetch(`/api/activities/${id}/status`, {
      method: "PUT",
      json: { status },
    }),
  );
}

export function useDeleteActivity(goalId: string, id: string) {
  return useGoalChange<void>(goalId, () =>
    apiFetch(`/api/activities/${id}`, { method: "DELETE" }),
  );
}
