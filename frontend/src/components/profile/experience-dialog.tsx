"use client";

import { type FormEvent, type ReactElement, useState } from "react";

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
import { Textarea } from "@/components/ui/textarea";
import { formErrors } from "@/lib/api/client";
import { type Experience, useSaveExperience } from "@/lib/api/profile";

type Props = { experience?: Experience; trigger: ReactElement };

/** Adds a role, or edits the one passed in. */
export function ExperienceDialog({ experience, trigger }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={trigger} />
      <DialogContent className="max-h-[calc(100svh-2rem)] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{experience ? "Edit role" : "Add role"}</DialogTitle>
          <DialogDescription>
            Leave the end date empty for your current role.
          </DialogDescription>
        </DialogHeader>
        {/* Separate component: closing the dialog discards its state. */}
        <ExperienceForm
          experience={experience}
          onSaved={() => setOpen(false)}
        />
      </DialogContent>
    </Dialog>
  );
}

function ExperienceForm({
  experience,
  onSaved,
}: {
  experience?: Experience;
  onSaved: () => void;
}) {
  const save = useSaveExperience(experience?.id);
  const errors = formErrors(save.error);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    save.mutate(
      {
        title: String(form.get("title")),
        company: String(form.get("company")),
        started_on: String(form.get("started_on")),
        ended_on: String(form.get("ended_on")) || null,
        description: String(form.get("description")),
      },
      { onSuccess: onSaved },
    );
  }

  return (
    <form method="post" onSubmit={handleSubmit} className="contents">
      <FieldGroup>
        <Field data-invalid={!!errors.fields.title}>
          <FieldLabel htmlFor="title">Job title</FieldLabel>
          <Input
            id="title"
            name="title"
            defaultValue={experience?.title}
            required
            maxLength={200}
            aria-invalid={!!errors.fields.title}
          />
          <FieldError>{errors.fields.title}</FieldError>
        </Field>

        <Field data-invalid={!!errors.fields.company}>
          <FieldLabel htmlFor="company">Company (optional)</FieldLabel>
          <Input
            id="company"
            name="company"
            defaultValue={experience?.company ?? ""}
            maxLength={200}
            aria-invalid={!!errors.fields.company}
          />
          <FieldError>{errors.fields.company}</FieldError>
        </Field>

        <div className="grid gap-5 sm:grid-cols-2">
          <Field data-invalid={!!errors.fields.started_on}>
            <FieldLabel htmlFor="started_on">Start date</FieldLabel>
            <Input
              id="started_on"
              name="started_on"
              type="date"
              defaultValue={experience?.started_on}
              required
              aria-invalid={!!errors.fields.started_on}
            />
            <FieldError>{errors.fields.started_on}</FieldError>
          </Field>

          <Field data-invalid={!!errors.fields.ended_on}>
            <FieldLabel htmlFor="ended_on">End date (optional)</FieldLabel>
            <Input
              id="ended_on"
              name="ended_on"
              type="date"
              defaultValue={experience?.ended_on ?? ""}
              aria-invalid={!!errors.fields.ended_on}
            />
            <FieldError>{errors.fields.ended_on}</FieldError>
          </Field>
        </div>

        <Field data-invalid={!!errors.fields.description}>
          <FieldLabel htmlFor="description">Description (optional)</FieldLabel>
          <Textarea
            id="description"
            name="description"
            defaultValue={experience?.description ?? ""}
            maxLength={5000}
            aria-invalid={!!errors.fields.description}
          />
          <FieldDescription>
            What you worked on, and the technologies you used.
          </FieldDescription>
          <FieldError>{errors.fields.description}</FieldError>
        </Field>

        <FieldError>{errors.form}</FieldError>
      </FieldGroup>
      <DialogFooter>
        <DialogClose render={<Button variant="outline" />}>Cancel</DialogClose>
        <Button type="submit" disabled={save.isPending}>
          {save.isPending ? "Saving…" : "Save role"}
        </Button>
      </DialogFooter>
    </form>
  );
}
