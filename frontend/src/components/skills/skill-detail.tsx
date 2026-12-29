"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";

import { ConfirmDeleteDialog } from "@/components/confirm-delete-dialog";
import { LoadError } from "@/components/load-error";
import { AssessDialog } from "@/components/skills/assess-dialog";
import { LevelMeter } from "@/components/skills/level-meter";
import { EditSkillDialog } from "@/components/skills/skill-dialog";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { FieldError } from "@/components/ui/field";
import { Skeleton } from "@/components/ui/skeleton";
import {
  type SkillWithHistory,
  useDeleteSkill,
  useSetSkillArchived,
  useSkill,
} from "@/lib/api/skills";
import { confidences } from "@/lib/skill-levels";

const dateFormat = new Intl.DateTimeFormat("en", { dateStyle: "medium" });

export function SkillDetail({ id }: { id: string }) {
  const { data: skill, error, refetch } = useSkill(id);
  return (
    <>
      <Link
        href="/skills"
        className="text-sm text-muted-foreground underline-offset-4 hover:underline"
      >
        ← All skills
      </Link>
      {skill ? (
        <SkillContent skill={skill} />
      ) : error ? (
        <LoadError
          title="Couldn't load this skill"
          message={error.message}
          onRetry={() => void refetch()}
        />
      ) : (
        <Skeleton className="h-48 w-full" />
      )}
    </>
  );
}

function SkillContent({ skill }: { skill: SkillWithHistory }) {
  const router = useRouter();
  const setArchived = useSetSkillArchived(skill.id);
  const remove = useDeleteSkill(skill.id);
  const isArchived = skill.archived_at !== null;

  return (
    <>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0 space-y-2 wrap-break-word">
          <h1 className="text-2xl font-semibold tracking-tight">
            {skill.name}
          </h1>
          <p className="text-sm text-muted-foreground">
            {[
              skill.kind === "soft" ? "Soft skill" : "Technical",
              skill.category,
              isArchived && "Archived",
            ]
              .filter(Boolean)
              .join(" · ")}
          </p>
          <div className="text-sm">
            <LevelMeter level={skill.assessments[0]?.level} />
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          {!isArchived && (
            <AssessDialog
              skill={skill}
              trigger={<Button>Add assessment</Button>}
            />
          )}
          <EditSkillDialog
            skill={skill}
            trigger={<Button variant="outline">Edit</Button>}
          />
          <Button
            variant="outline"
            onClick={() => setArchived.mutate(!isArchived)}
            disabled={setArchived.isPending}
          >
            {isArchived ? "Restore" : "Archive"}
          </Button>
          <ConfirmDeleteDialog
            trigger={<Button variant="destructive">Delete</Button>}
            title={`Delete ${skill.name}?`}
            description="This permanently deletes the skill and all its assessments. To keep the history, archive it instead."
            mutation={remove}
            onConfirm={() =>
              remove.mutate(undefined, {
                onSuccess: () => router.replace("/skills"),
              })
            }
          />
        </div>
      </div>
      <FieldError>{setArchived.error?.message}</FieldError>

      <Card>
        <CardHeader>
          <CardTitle>
            <h2>Assessment history</h2>
          </CardTitle>
          <CardDescription>
            Newest first. To correct a level, add a new assessment.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {skill.assessments.length === 0 ? (
            <p className="text-muted-foreground">No assessments yet.</p>
          ) : (
            <ol className="divide-y">
              {skill.assessments.map((assessment) => (
                <li
                  key={assessment.id}
                  className="space-y-1 py-4 first:pt-0 last:pb-0"
                >
                  <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
                    <LevelMeter level={assessment.level} />
                    <span className="text-muted-foreground">
                      {confidences[assessment.confidence - 1]} ·{" "}
                      {dateFormat.format(new Date(assessment.assessed_at))}
                    </span>
                  </div>
                  {assessment.evidence && (
                    <p className="wrap-break-word whitespace-pre-line">
                      {assessment.evidence}
                    </p>
                  )}
                </li>
              ))}
            </ol>
          )}
        </CardContent>
      </Card>
    </>
  );
}
