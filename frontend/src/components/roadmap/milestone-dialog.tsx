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
  FieldError,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { formErrors } from "@/lib/api/client";
import { type Milestone, useSaveMilestone } from "@/lib/api/roadmap";

type Props = { goalId: string; milestone?: Milestone; trigger: ReactElement };

/** Adds a milestone, or edits the one passed in. */
export function MilestoneDialog({ goalId, milestone, trigger }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={trigger} />
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>
            {milestone ? "Edit milestone" : "Add milestone"}
          </DialogTitle>
          <DialogDescription>
            A result you can show, usually about a month of work.
          </DialogDescription>
        </DialogHeader>
        <MilestoneForm
          goalId={goalId}
          milestone={milestone}
          onSaved={() => setOpen(false)}
        />
      </DialogContent>
    </Dialog>
  );
}

function MilestoneForm({
  goalId,
  milestone,
  onSaved,
}: {
  goalId: string;
  milestone?: Milestone;
  onSaved: () => void;
}) {
  const save = useSaveMilestone(goalId, milestone?.id);
  const errors = formErrors(save.error);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    save.mutate(
      {
        title: String(form.get("title")),
        due_on: String(form.get("due_on")),
      },
      { onSuccess: onSaved },
    );
  }

  return (
    <form method="post" onSubmit={handleSubmit} className="contents">
      <FieldGroup>
        <Field data-invalid={!!errors.fields.title}>
          <FieldLabel htmlFor="title">Milestone</FieldLabel>
          <Input
            id="title"
            name="title"
            defaultValue={milestone?.title}
            placeholder="Build and deploy one API"
            required
            maxLength={200}
            aria-invalid={!!errors.fields.title}
          />
          <FieldError>{errors.fields.title}</FieldError>
        </Field>

        <Field data-invalid={!!errors.fields.due_on}>
          <FieldLabel htmlFor="due_on">Due date</FieldLabel>
          <Input
            id="due_on"
            name="due_on"
            type="date"
            defaultValue={milestone?.due_on}
            required
            aria-invalid={!!errors.fields.due_on}
          />
          <FieldError>{errors.fields.due_on}</FieldError>
        </Field>

        <FieldError>{errors.form}</FieldError>
      </FieldGroup>
      <DialogFooter>
        <DialogClose render={<Button variant="outline" />}>Cancel</DialogClose>
        <Button type="submit" disabled={save.isPending}>
          {save.isPending ? "Saving…" : "Save milestone"}
        </Button>
      </DialogFooter>
    </form>
  );
}
