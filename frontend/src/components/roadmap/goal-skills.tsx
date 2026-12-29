"use client";

import { XIcon } from "lucide-react";
import Link from "next/link";
import type { ComponentProps, FormEvent } from "react";

import { NativeSelect } from "@/components/native-select";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { FieldError } from "@/components/ui/field";
import {
  type GoalDetail,
  type SkillTarget,
  useRemoveSkillTarget,
  useSetSkillTarget,
} from "@/lib/api/roadmap";
import { useSkills } from "@/lib/api/skills";
import { levels } from "@/lib/skill-levels";

export function GoalSkills({ goal }: { goal: GoalDetail }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <h2>Skills this goal needs</h2>
        </CardTitle>
        <CardDescription>
          The gap is the target level minus your current level.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {goal.skills.length > 0 && (
          <ul className="divide-y">
            {goal.skills.map((target) => (
              <TargetRow
                key={target.skill_id}
                goalId={goal.id}
                target={target}
              />
            ))}
          </ul>
        )}
        <AddTarget goal={goal} />
      </CardContent>
    </Card>
  );
}

function describeGap({ current_level, gap }: SkillTarget) {
  if (current_level === null || gap === null) return "Not assessed";
  const current = `Now ${current_level}`;
  if (gap === 0) return `${current} · reached`;
  return `${current} · ${gap} ${gap === 1 ? "level" : "levels"} to go`;
}

function TargetRow({
  goalId,
  target,
}: {
  goalId: string;
  target: SkillTarget;
}) {
  const setTarget = useSetSkillTarget(goalId);
  const remove = useRemoveSkillTarget(goalId, target.skill_id);
  const error = setTarget.error ?? remove.error;

  return (
    <li className="space-y-1 py-3 first:pt-0 last:pb-0">
      <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
        <div className="min-w-0 wrap-break-word">
          <Link
            href={`/skills/${target.skill_id}`}
            className="font-medium underline-offset-4 hover:underline"
          >
            {target.name}
          </Link>
          <span className="text-muted-foreground"> · {describeGap(target)}</span>
        </div>
        <div className="flex items-center gap-1">
          <LevelSelect
            aria-label={`Target level for ${target.name}`}
            // Show the new choice while it is being saved.
            value={
              setTarget.isPending
                ? setTarget.variables.level
                : target.target_level
            }
            disabled={setTarget.isPending}
            onChange={(event) =>
              setTarget.mutate({
                skillId: target.skill_id,
                level: Number(event.target.value),
              })
            }
          />
          <Button
            variant="ghost"
            size="icon"
            aria-label={`Remove ${target.name} from this goal`}
            onClick={() => remove.mutate()}
            disabled={remove.isPending}
          >
            <XIcon />
          </Button>
        </div>
      </div>
      <FieldError>{error?.message}</FieldError>
    </li>
  );
}

function AddTarget({ goal }: { goal: GoalDetail }) {
  const { data: skills, error } = useSkills({ archived: false });
  const setTarget = useSetSkillTarget(goal.id);

  if (!skills) return <FieldError>{error?.message}</FieldError>;

  const used = new Set(goal.skills.map((target) => target.skill_id));
  const available = skills.filter((skill) => !used.has(skill.id));
  if (available.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        {skills.length === 0 ? "You have no skills yet. " : "Need another? "}
        <Link href="/skills" className="underline underline-offset-4">
          Add a skill
        </Link>{" "}
        first, then choose it here.
      </p>
    );
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setTarget.mutate({
      skillId: String(form.get("skill_id")),
      level: Number(form.get("target_level")),
    });
  }

  return (
    <form method="post" onSubmit={handleSubmit} className="space-y-2">
      <div className="flex flex-wrap gap-2">
        <NativeSelect
          // Starts empty again once the chosen skill has moved to the list.
          key={available.length}
          name="skill_id"
          aria-label="Skill to add"
          required
          defaultValue=""
          className="w-auto min-w-40 flex-1"
        >
          <option value="" disabled>
            Choose a skill
          </option>
          {available.map((skill) => (
            <option key={skill.id} value={skill.id}>
              {skill.name}
            </option>
          ))}
        </NativeSelect>
        <LevelSelect
          name="target_level"
          aria-label="Target level"
          defaultValue={3}
        />
        <Button type="submit" variant="outline" disabled={setTarget.isPending}>
          Add
        </Button>
      </div>
      <FieldError>{setTarget.error?.message}</FieldError>
    </form>
  );
}

/** Level 0 is left out: a goal can't aim for it. */
function LevelSelect(props: ComponentProps<typeof NativeSelect>) {
  return (
    <NativeSelect className="w-auto" {...props}>
      {levels.slice(1).map(({ name }, index) => (
        <option key={name} value={index + 1}>
          Target {index + 1} · {name}
        </option>
      ))}
    </NativeSelect>
  );
}
