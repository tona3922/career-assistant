"use client";

import { PlusIcon } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { ConfirmDeleteDialog } from "@/components/confirm-delete-dialog";
import { LoadError } from "@/components/load-error";
import { EditGoalDialog } from "@/components/roadmap/goal-dialog";
import { GoalSkills } from "@/components/roadmap/goal-skills";
import { MilestoneDialog } from "@/components/roadmap/milestone-dialog";
import { MilestoneSection } from "@/components/roadmap/milestone-section";
import { ProgressBar } from "@/components/roadmap/progress-bar";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import {
  type GoalDetail as Goal,
  useDeleteGoal,
  useGoal,
} from "@/lib/api/roadmap";
import { formatDate } from "@/lib/dates";

const statusNames = {
  active: "Active",
  paused: "Paused",
  completed: "Completed",
};

export function GoalDetail({ id }: { id: string }) {
  const { data: goal, error, refetch } = useGoal(id);
  return (
    <>
      <Link
        href="/roadmap"
        className="text-sm text-muted-foreground underline-offset-4 hover:underline"
      >
        ← All goals
      </Link>
      {goal ? (
        <GoalContent goal={goal} />
      ) : error ? (
        <LoadError
          title="Couldn't load this goal"
          message={error.message}
          onRetry={() => void refetch()}
        />
      ) : (
        <Skeleton className="h-48 w-full" />
      )}
    </>
  );
}

function GoalContent({ goal }: { goal: Goal }) {
  const router = useRouter();
  const remove = useDeleteGoal(goal.id);

  return (
    <>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0 space-y-2 wrap-break-word">
          <h1 className="text-2xl font-semibold tracking-tight">
            {goal.title}
          </h1>
          <p className="text-sm text-muted-foreground">
            {statusNames[goal.status]}
            {goal.target_date && ` · by ${formatDate(goal.target_date)}`}
          </p>
          <div className="text-sm">
            <ProgressBar progress={goal.progress} />
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <EditGoalDialog
            goal={goal}
            trigger={<Button variant="outline">Edit</Button>}
          />
          <ConfirmDeleteDialog
            trigger={<Button variant="destructive">Delete</Button>}
            title={`Delete ${goal.title}?`}
            description="This permanently deletes the goal with its milestones and activities. Your skills are kept. To keep the goal, mark it as paused or completed instead."
            mutation={remove}
            onConfirm={() =>
              remove.mutate(undefined, {
                onSuccess: () => router.replace("/roadmap"),
              })
            }
          />
        </div>
      </div>
      {goal.description && (
        <p className="text-sm wrap-break-word whitespace-pre-line">
          {goal.description}
        </p>
      )}

      <GoalSkills goal={goal} />

      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">Milestones</h2>
        <MilestoneDialog
          goalId={goal.id}
          trigger={
            <Button variant="outline">
              <PlusIcon data-icon="inline-start" />
              Add milestone
            </Button>
          }
        />
      </div>
      {goal.milestones.length === 0 ? (
        <p className="text-sm text-muted-foreground">
          No milestones yet. Add one result to reach in the next month.
        </p>
      ) : (
        goal.milestones.map((milestone) => (
          <MilestoneSection
            key={milestone.id}
            goalId={goal.id}
            milestone={milestone}
          />
        ))
      )}
    </>
  );
}
