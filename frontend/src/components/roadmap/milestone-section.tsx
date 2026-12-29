"use client";

import { PencilIcon, PlusIcon, Trash2Icon } from "lucide-react";

import { ConfirmDeleteDialog } from "@/components/confirm-delete-dialog";
import { ActivityDialog } from "@/components/roadmap/activity-dialog";
import { ActivityRow } from "@/components/roadmap/activity-row";
import { MilestoneDialog } from "@/components/roadmap/milestone-dialog";
import { ProgressBar } from "@/components/roadmap/progress-bar";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardAction,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  type MilestoneWithActivities,
  useDeleteMilestone,
} from "@/lib/api/roadmap";
import { formatDate } from "@/lib/dates";

type Props = { goalId: string; milestone: MilestoneWithActivities };

export function MilestoneSection({ goalId, milestone }: Props) {
  const remove = useDeleteMilestone(goalId, milestone.id);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="min-w-0 wrap-break-word">
          <h3>{milestone.title}</h3>
        </CardTitle>
        <CardDescription>Due {formatDate(milestone.due_on)}</CardDescription>
        <CardAction className="flex">
          <MilestoneDialog
            goalId={goalId}
            milestone={milestone}
            trigger={
              <Button
                variant="ghost"
                size="icon"
                aria-label={`Edit ${milestone.title}`}
              >
                <PencilIcon />
              </Button>
            }
          />
          <ConfirmDeleteDialog
            trigger={
              <Button
                variant="ghost"
                size="icon"
                aria-label={`Delete ${milestone.title}`}
              >
                <Trash2Icon />
              </Button>
            }
            title={`Delete ${milestone.title}?`}
            description="This permanently deletes the milestone and its activities."
            mutation={remove}
            onConfirm={() => remove.mutate()}
          />
        </CardAction>
      </CardHeader>
      <CardContent className="space-y-4">
        {milestone.activities.length > 0 && (
          <ul className="divide-y">
            {milestone.activities.map((activity) => (
              <ActivityRow
                key={activity.id}
                goalId={goalId}
                milestoneId={milestone.id}
                activity={activity}
              />
            ))}
          </ul>
        )}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <ProgressBar progress={milestone.progress} />
          <ActivityDialog
            goalId={goalId}
            milestoneId={milestone.id}
            trigger={
              <Button variant="outline" size="sm">
                <PlusIcon data-icon="inline-start" />
                Add activity
              </Button>
            }
          />
        </div>
      </CardContent>
    </Card>
  );
}
