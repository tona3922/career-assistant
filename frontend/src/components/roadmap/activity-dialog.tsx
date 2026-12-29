"use client";

import { type FormEvent, type ReactElement, useState } from "react";

import { NativeSelect } from "@/components/native-select";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  Field,
  FieldDescription,
  FieldError,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { formErrors } from "@/lib/api/client";
import { type Activity, useSaveActivity } from "@/lib/api/roadmap";
import { useSkills } from "@/lib/api/skills";
import { mondayOf } from "@/lib/dates";

type Props = {
  goalId: string;
  milestoneId: string;
  activity?: Activity;
  trigger: ReactElement;
};

/** Adds an activity to a milestone, or edits the one passed in. */
export function ActivityDialog({ trigger, ...props }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={trigger} />
      <DialogContent className="max-h-[calc(100svh-2rem)] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>
            {props.activity ? "Edit activity" : "Add activity"}
          </DialogTitle>
          <DialogDescription>
            One piece of work you can finish within a week.
          </DialogDescription>
        </DialogHeader>
        <ActivityForm {...props} onSaved={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}

function ActivityForm({
  goalId,
  milestoneId,
  activity,
  onSaved,
}: Omit<Props, "trigger"> & { onSaved: () => void }) {
  const { data: skills = [] } = useSkills({ archived: false });
  const save = useSaveActivity(goalId, milestoneId, activity?.id);
  const errors = formErrors(save.error);

  const [skillId, setSkillId] = useState(activity?.skill_id ?? "");
  const isListed = skills.some(({ id }) => id === skillId);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const week = String(form.get("week_of"));
    const minutes = String(form.get("estimated_minutes"));
    save.mutate(
      {
        title: String(form.get("title")),
        week_of: week ? mondayOf(week) : null,
        estimated_minutes: minutes ? Number(minutes) : null,
        skill_id: skillId || null,
      },
      { onSuccess: onSaved },
    );
  }

  return (
    <form method="post" onSubmit={handleSubmit} className="contents">
      <FieldGroup>
        <Field data-invalid={!!errors.fields.title}>
          <FieldLabel htmlFor="title">Activity</FieldLabel>
          <Input
            id="title"
            name="title"
            defaultValue={activity?.title}
            placeholder="Write the database schema"
            required
            maxLength={200}
            aria-invalid={!!errors.fields.title}
          />
          <FieldError>{errors.fields.title}</FieldError>
        </Field>

        <div className="grid gap-5 sm:grid-cols-2">
          <Field data-invalid={!!errors.fields.week_of}>
            <FieldLabel htmlFor="week_of">Week (optional)</FieldLabel>
            <Input
              id="week_of"
              name="week_of"
              type="date"
              defaultValue={activity?.week_of ?? ""}
              aria-invalid={!!errors.fields.week_of}
            />
            <FieldDescription>Pick any day in that week.</FieldDescription>
            <FieldError>{errors.fields.week_of}</FieldError>
          </Field>

          <Field data-invalid={!!errors.fields.estimated_minutes}>
            <FieldLabel htmlFor="estimated_minutes">
              Minutes needed (optional)
            </FieldLabel>
            <Input
              id="estimated_minutes"
              name="estimated_minutes"
              type="number"
              inputMode="numeric"
              min={1}
              max={10080}
              defaultValue={activity?.estimated_minutes ?? ""}
              aria-invalid={!!errors.fields.estimated_minutes}
            />
            <FieldError>{errors.fields.estimated_minutes}</FieldError>
          </Field>
        </div>

        <Field>
          <FieldLabel htmlFor="skill_id">
            Skill it practises (optional)
          </FieldLabel>
          <NativeSelect
            id="skill_id"
            value={skillId}
            onChange={(event) => setSkillId(event.target.value)}
          >
            <option value="">None</option>
            {/* Keeps the link when the skill is archived or still loading. */}
            {skillId && !isListed && (
              <option value={skillId}>Current skill</option>
            )}
            {skills.map((skill) => (
              <option key={skill.id} value={skill.id}>
                {skill.name}
              </option>
            ))}
          </NativeSelect>
        </Field>

        <FieldError>{errors.form}</FieldError>
      </FieldGroup>
      <DialogFooter>
        <DialogClose render={<Button variant="outline" />}>Cancel</DialogClose>
        <Button type="submit" disabled={save.isPending}>
          {save.isPending ? "Saving…" : "Save activity"}
        </Button>
      </DialogFooter>
    </form>
  );
}
