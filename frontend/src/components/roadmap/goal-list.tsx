"use client";

import { PlusIcon } from "lucide-react";
import Link from "next/link";

import { LoadError } from "@/components/load-error";
import { AddGoalDialog } from "@/components/roadmap/goal-dialog";
import { ProgressBar } from "@/components/roadmap/progress-bar";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { type GoalWithProgress, useGoals } from "@/lib/api/roadmap";
import { formatDate } from "@/lib/dates";

const groups = [
  { status: "active", title: "Active goals" },
  { status: "paused", title: "Paused" },
  { status: "completed", title: "Completed" },
] as const;

export function GoalList() {
  const { data: goals, error, refetch } = useGoals();

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">Roadmap</h1>
        <AddGoalDialog
          trigger={
            <Button>
              <PlusIcon data-icon="inline-start" />
              Add goal
            </Button>
          }
        />
      </div>

      {goals ? (
        <GoalGroups goals={goals} />
      ) : error ? (
        <LoadError
          title="Couldn't load your goals"
          message={error.message}
          onRetry={() => void refetch()}
        />
      ) : (
        <Skeleton className="h-48 w-full" />
      )}
    </>
  );
}

function GoalGroups({ goals }: { goals: GoalWithProgress[] }) {
  if (goals.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        No goals yet. Start with the one that matters most to you now.
      </p>
    );
  }
  return groups.map(({ status, title }) => {
    const inGroup = goals.filter((goal) => goal.status === status);
    if (inGroup.length === 0) return null;
    return (
      <Card key={status}>
        <CardHeader>
          <CardTitle>
            <h2>{title}</h2>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="divide-y">
            {inGroup.map((goal) => (
              <li
                key={goal.id}
                className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 py-3 first:pt-0 last:pb-0"
              >
                <div className="min-w-0 wrap-break-word">
                  <Link
                    href={`/roadmap/${goal.id}`}
                    className="font-medium underline-offset-4 hover:underline"
                  >
                    {goal.title}
                  </Link>
                  {goal.target_date && (
                    <span className="text-muted-foreground">
                      {" "}
                      · by {formatDate(goal.target_date)}
                    </span>
                  )}
                </div>
                <ProgressBar progress={goal.progress} />
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
    );
  });
}
