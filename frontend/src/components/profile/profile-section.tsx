"use client";

import type { FormEvent } from "react";

import { LoadError } from "@/components/load-error";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Field,
  FieldDescription,
  FieldError,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { formErrors } from "@/lib/api/client";
import { type Profile, useProfile, useSaveProfile } from "@/lib/api/profile";

export function ProfileSection() {
  const { data: profile, error, refetch } = useProfile();

  if (profile !== undefined) return <ProfileForm profile={profile} />;
  if (error) {
    return (
      <LoadError
        title="Couldn't load your profile"
        message={error.message}
        onRetry={() => void refetch()}
      />
    );
  }
  return <Skeleton className="h-96 w-full" />;
}

function ProfileForm({ profile }: { profile: Profile | null }) {
  const save = useSaveProfile();
  const errors = formErrors(save.error);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    save.mutate({
      career_direction: String(form.get("career_direction")),
      summary: String(form.get("summary")),
      learning_style: String(form.get("learning_style")),
      planning_horizon_months: Number(form.get("planning_horizon_months")),
      weekly_minutes: Math.round(Number(form.get("weekly_hours")) * 60),
      timezone: String(form.get("timezone")),
    });
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Direction and availability</CardTitle>
        <CardDescription>
          What you&apos;re working toward and the time you can give it.
        </CardDescription>
      </CardHeader>
      {/* Editing clears the last result, so "Saved" never describes old text. */}
      <form
        method="post"
        onSubmit={handleSubmit}
        onChange={() => !save.isIdle && !save.isPending && save.reset()}
        className="contents"
      >
        <CardContent>
          <FieldGroup>
            <Field data-invalid={!!errors.fields.career_direction}>
              <FieldLabel htmlFor="career_direction">
                Career direction
              </FieldLabel>
              <Input
                id="career_direction"
                name="career_direction"
                defaultValue={profile?.career_direction}
                placeholder="Software Engineer"
                required
                maxLength={200}
                aria-invalid={!!errors.fields.career_direction}
              />
              <FieldError>{errors.fields.career_direction}</FieldError>
            </Field>

            <Field data-invalid={!!errors.fields.summary}>
              <FieldLabel htmlFor="summary">Summary (optional)</FieldLabel>
              <Textarea
                id="summary"
                name="summary"
                defaultValue={profile?.summary ?? ""}
                placeholder="Your background, and what you want to get better at."
                maxLength={5000}
                aria-invalid={!!errors.fields.summary}
              />
              <FieldError>{errors.fields.summary}</FieldError>
            </Field>

            <Field data-invalid={!!errors.fields.learning_style}>
              <FieldLabel htmlFor="learning_style">
                Learning style (optional)
              </FieldLabel>
              <Input
                id="learning_style"
                name="learning_style"
                defaultValue={profile?.learning_style ?? ""}
                placeholder="A balance of theory and practice"
                maxLength={200}
                aria-invalid={!!errors.fields.learning_style}
              />
              <FieldError>{errors.fields.learning_style}</FieldError>
            </Field>

            <div className="grid gap-5 sm:grid-cols-2">
              <Field data-invalid={!!errors.fields.planning_horizon_months}>
                <FieldLabel htmlFor="planning_horizon_months">
                  Planning horizon (months)
                </FieldLabel>
                <Input
                  id="planning_horizon_months"
                  name="planning_horizon_months"
                  type="number"
                  min={1}
                  max={60}
                  required
                  defaultValue={profile?.planning_horizon_months ?? 6}
                  aria-invalid={!!errors.fields.planning_horizon_months}
                />
                <FieldError>{errors.fields.planning_horizon_months}</FieldError>
              </Field>

              <Field data-invalid={!!errors.fields.weekly_minutes}>
                <FieldLabel htmlFor="weekly_hours">
                  Learning time (hours a week)
                </FieldLabel>
                <Input
                  id="weekly_hours"
                  name="weekly_hours"
                  type="number"
                  min={0}
                  max={168}
                  step="any"
                  required
                  defaultValue={(profile?.weekly_minutes ?? 360) / 60}
                  aria-invalid={!!errors.fields.weekly_minutes}
                />
                <FieldError>{errors.fields.weekly_minutes}</FieldError>
              </Field>
            </div>

            <Field data-invalid={!!errors.fields.timezone}>
              <FieldLabel htmlFor="timezone">Time zone</FieldLabel>
              <Input
                id="timezone"
                name="timezone"
                list="timezones"
                required
                autoComplete="off"
                defaultValue={
                  profile?.timezone ??
                  Intl.DateTimeFormat().resolvedOptions().timeZone
                }
                aria-invalid={!!errors.fields.timezone}
              />
              <datalist id="timezones">
                {Intl.supportedValuesOf("timeZone").map((name) => (
                  <option key={name} value={name} />
                ))}
              </datalist>
              <FieldDescription>
                Decides when your week starts and ends.
              </FieldDescription>
              <FieldError>{errors.fields.timezone}</FieldError>
            </Field>
          </FieldGroup>
        </CardContent>
        <CardFooter className="justify-end gap-3">
          <FieldError>{errors.form}</FieldError>
          <p role="status" className="text-sm text-muted-foreground">
            {save.isSuccess && "Saved."}
          </p>
          <Button type="submit" disabled={save.isPending}>
            {save.isPending ? "Saving…" : "Save profile"}
          </Button>
        </CardFooter>
      </form>
    </Card>
  );
}
