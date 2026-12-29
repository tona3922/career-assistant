"use client";

import { PencilIcon, PlusIcon } from "lucide-react";

import { LoadError } from "@/components/load-error";
import { DeleteExperienceDialog } from "@/components/profile/delete-experience-dialog";
import { ExperienceDialog } from "@/components/profile/experience-dialog";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardAction,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { type Experience, useExperiences } from "@/lib/api/profile";

// Dates have no time or zone; reading them as UTC stops the month from shifting.
const monthFormat = new Intl.DateTimeFormat("en", {
  month: "short",
  year: "numeric",
  timeZone: "UTC",
});

function formatPeriod({ started_on, ended_on }: Experience) {
  const start = monthFormat.format(new Date(started_on));
  const end = ended_on ? monthFormat.format(new Date(ended_on)) : "Present";
  return `${start} – ${end}`;
}

export function ExperienceSection() {
  const { data: experiences, error, refetch } = useExperiences();

  return (
    <Card>
      <CardHeader>
        <CardTitle>Work experience</CardTitle>
        <CardDescription>Your current and past roles.</CardDescription>
        <CardAction>
          <ExperienceDialog
            trigger={
              <Button variant="outline">
                <PlusIcon data-icon="inline-start" />
                Add role
              </Button>
            }
          />
        </CardAction>
      </CardHeader>
      <CardContent>
        {experiences ? (
          <ExperienceList experiences={experiences} />
        ) : error ? (
          <LoadError
            title="Couldn't load your work experience"
            message={error.message}
            onRetry={() => void refetch()}
          />
        ) : (
          <Skeleton className="h-16 w-full" />
        )}
      </CardContent>
    </Card>
  );
}

function ExperienceList({ experiences }: { experiences: Experience[] }) {
  if (experiences.length === 0) {
    return <p className="text-muted-foreground">No roles added yet.</p>;
  }
  return (
    <ul className="divide-y">
      {experiences.map((experience) => (
        <li
          key={experience.id}
          className="flex items-start gap-2 py-4 first:pt-0 last:pb-0"
        >
          <div className="min-w-0 flex-1 wrap-break-word">
            <h3 className="font-medium">{experience.title}</h3>
            <p className="text-muted-foreground">
              {[experience.company, formatPeriod(experience)]
                .filter(Boolean)
                .join(" · ")}
            </p>
            {experience.description && (
              <p className="mt-2 whitespace-pre-line">
                {experience.description}
              </p>
            )}
          </div>
          <ExperienceDialog
            experience={experience}
            trigger={
              <Button
                variant="ghost"
                size="icon"
                aria-label={`Edit ${experience.title}`}
              >
                <PencilIcon />
              </Button>
            }
          />
          <DeleteExperienceDialog experience={experience} />
        </li>
      ))}
    </ul>
  );
}
