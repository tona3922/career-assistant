"use client";

import { PencilIcon, Trash2Icon } from "lucide-react";

import { ConfirmDeleteDialog } from "@/components/confirm-delete-dialog";
import { ActivityDialog } from "@/components/roadmap/activity-dialog";
import { Button } from "@/components/ui/button";
import { FieldError } from "@/components/ui/field";
import {
  type Activity,
  useDeleteActivity,
  useSetActivityStatus,
} from "@/lib/api/roadmap";
import { useSkills } from "@/lib/api/skills";
import { formatDate } from "@/lib/dates";
import { cn } from "@/lib/utils";

type Props = { goalId: string; milestoneId: string; activity: Activity };

export function ActivityRow({ goalId, milestoneId, activity }: Props) {
  const { data: skills } = useSkills({ archived: false });
  const setStatus = useSetActivityStatus(goalId, activity.id);
  const remove = useDeleteActivity(goalId, activity.id);

  // Show the new status while it is being saved.
  const status = setStatus.isPending ? setStatus.variables : activity.status;
  const skill = skills?.find(({ id }) => id === activity.skill_id);
  const details = [
    status === "skipped" && "Skipped",
    activity.week_of
      ? `Week of ${formatDate(activity.week_of)}`
      : "Not planned yet",
    activity.estimated_minutes && `${activity.estimated_minutes} min`,
    skill?.name,
  ].filter(Boolean);

  return (
    <li className="space-y-1 py-3 first:pt-0 last:pb-0">
      <div className="flex items-start gap-3">
        <input
          type="checkbox"
          aria-label={`${activity.title} is done`}
          className="mt-0.5 size-4 shrink-0 accent-primary"
          checked={status === "done"}
          disabled={setStatus.isPending}
          onChange={(event) =>
            setStatus.mutate(event.target.checked ? "done" : "todo")
          }
        />
        <div className="min-w-0 flex-1 wrap-break-word">
          <p
            className={cn(
              status !== "todo" && "text-muted-foreground",
              status === "skipped" && "line-through",
            )}
          >
            {activity.title}
          </p>
          <p className="text-muted-foreground">{details.join(" · ")}</p>
        </div>
        <div className="flex shrink-0">
          {status !== "done" && (
            <Button
              variant="ghost"
              size="sm"
              disabled={setStatus.isPending}
              onClick={() =>
                setStatus.mutate(status === "skipped" ? "todo" : "skipped")
              }
            >
              {status === "skipped" ? "Undo skip" : "Skip"}
            </Button>
          )}
          <ActivityDialog
            goalId={goalId}
            milestoneId={milestoneId}
            activity={activity}
            trigger={
              <Button
                variant="ghost"
                size="icon-sm"
                aria-label={`Edit ${activity.title}`}
              >
                <PencilIcon />
              </Button>
            }
          />
          <ConfirmDeleteDialog
            trigger={
              <Button
                variant="ghost"
                size="icon-sm"
                aria-label={`Delete ${activity.title}`}
              >
                <Trash2Icon />
              </Button>
            }
            title={`Delete ${activity.title}?`}
            description="This permanently deletes the activity. If you decided not to do it, you can skip it instead."
            mutation={remove}
            onConfirm={() => remove.mutate()}
          />
        </div>
      </div>
      <FieldError>{setStatus.error?.message}</FieldError>
    </li>
  );
}
