"use client";

import { PlusIcon } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { LoadError } from "@/components/load-error";
import { LevelMeter } from "@/components/skills/level-meter";
import { AddSkillDialog } from "@/components/skills/skill-dialog";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { type SkillWithLevel, useSkills } from "@/lib/api/skills";

const groups = [
  { kind: "technical", title: "Technical" },
  { kind: "soft", title: "Soft skills" },
] as const;

export function SkillList() {
  const [archived, setArchived] = useState(false);
  const { data: skills, error, refetch } = useSkills({ archived });

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">
          {archived ? "Archived skills" : "Skills"}
        </h1>
        <div className="flex gap-2">
          <Button variant="ghost" onClick={() => setArchived(!archived)}>
            {archived ? "Show active" : "Show archived"}
          </Button>
          <AddSkillDialog
            trigger={
              <Button>
                <PlusIcon data-icon="inline-start" />
                Add skill
              </Button>
            }
          />
        </div>
      </div>

      {skills ? (
        <SkillGroups skills={skills} archived={archived} />
      ) : error ? (
        <LoadError
          title="Couldn't load your skills"
          message={error.message}
          onRetry={() => void refetch()}
        />
      ) : (
        <Skeleton className="h-48 w-full" />
      )}
    </>
  );
}

function SkillGroups({
  skills,
  archived,
}: {
  skills: SkillWithLevel[];
  archived: boolean;
}) {
  if (skills.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        {archived
          ? "No archived skills."
          : "No skills yet. Add the ones you use now and the ones you want to grow."}
      </p>
    );
  }
  return groups.map(({ kind, title }) => {
    const inGroup = skills.filter((skill) => skill.kind === kind);
    if (inGroup.length === 0) return null;
    return (
      <Card key={kind}>
        <CardHeader>
          <CardTitle>
            <h2>{title}</h2>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="divide-y">
            {inGroup.map((skill) => (
              <li
                key={skill.id}
                className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 py-3 first:pt-0 last:pb-0"
              >
                <div className="min-w-0 wrap-break-word">
                  <Link
                    href={`/skills/${skill.id}`}
                    className="font-medium underline-offset-4 hover:underline"
                  >
                    {skill.name}
                  </Link>
                  {skill.category && (
                    <span className="text-muted-foreground">
                      {" "}
                      · {skill.category}
                    </span>
                  )}
                </div>
                <LevelMeter level={skill.current?.level} />
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
    );
  });
}
