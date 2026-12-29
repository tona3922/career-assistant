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
  FieldError,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { type ApiError, formErrors } from "@/lib/api/client";
import {
  type Goal,
  type GoalInput,
  type GoalStatus,
  useCreateGoal,
  useUpdateGoal,
} from "@/lib/api/roadmap";

export function AddGoalDialog({ trigger }: { trigger: ReactElement }) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={trigger} />
      <DialogContent className="max-h-[calc(100svh-2rem)] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Add goal</DialogTitle>
          <DialogDescription>
            Something you want to reach in your career. You can add the skills
            and steps next.
          </DialogDescription>
        </DialogHeader>
        <AddGoalForm onSaved={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}

export function EditGoalDialog({
  goal,
  trigger,
}: {
  goal: Goal;
  trigger: ReactElement;
}) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={trigger} />
      <DialogContent className="max-h-[calc(100svh-2rem)] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Edit goal</DialogTitle>
          <DialogDescription>
            Finishing the activities doesn&apos;t complete a goal. You decide
            when it is done.
          </DialogDescription>
        </DialogHeader>
        <EditGoalForm goal={goal} onSaved={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}

function AddGoalForm({ onSaved }: { onSaved: () => void }) {
  const create = useCreateGoal();
  return (
    <GoalForm
      isPending={create.isPending}
      error={create.error}
      onSubmit={(input) => create.mutate(input, { onSuccess: onSaved })}
    />
  );
}

function EditGoalForm({ goal, onSaved }: { goal: Goal; onSaved: () => void }) {
  const update = useUpdateGoal(goal.id);
  return (
    <GoalForm
      goal={goal}
      isPending={update.isPending}
      error={update.error}
      onSubmit={(input) => update.mutate(input, { onSuccess: onSaved })}
    />
  );
}

/** A new goal is always active, so the status only shows when editing. */
function GoalForm({
  goal,
  isPending,
  error,
  onSubmit,
}: {
  goal?: Goal;
  isPending: boolean;
  error: ApiError | null;
  onSubmit: (input: GoalInput) => void;
}) {
  const errors = formErrors(error);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    onSubmit({
      title: String(form.get("title")),
      description: String(form.get("description")),
      target_date: String(form.get("target_date")) || null,
      status: (form.get("status") ?? "active") as GoalStatus,
    });
  }

  return (
    <form method="post" onSubmit={handleSubmit} className="contents">
      <FieldGroup>
        <Field data-invalid={!!errors.fields.title}>
          <FieldLabel htmlFor="title">Goal</FieldLabel>
          <Input
            id="title"
            name="title"
            defaultValue={goal?.title}
            placeholder="Become a full-stack engineer"
            required
            maxLength={200}
            aria-invalid={!!errors.fields.title}
          />
          <FieldError>{errors.fields.title}</FieldError>
        </Field>

        <div className="grid gap-5 sm:grid-cols-2">
          <Field data-invalid={!!errors.fields.target_date}>
            <FieldLabel htmlFor="target_date">
              Target date (optional)
            </FieldLabel>
            <Input
              id="target_date"
              name="target_date"
              type="date"
              defaultValue={goal?.target_date ?? ""}
              aria-invalid={!!errors.fields.target_date}
            />
            <FieldError>{errors.fields.target_date}</FieldError>
          </Field>

          {goal && (
            <Field>
              <FieldLabel htmlFor="status">Status</FieldLabel>
              <NativeSelect
                id="status"
                name="status"
                defaultValue={goal.status}
              >
                <option value="active">Active</option>
                <option value="paused">Paused</option>
                <option value="completed">Completed</option>
              </NativeSelect>
            </Field>
          )}
        </div>

        <Field data-invalid={!!errors.fields.description}>
          <FieldLabel htmlFor="description">
            Why it matters (optional)
          </FieldLabel>
          <Textarea
            id="description"
            name="description"
            defaultValue={goal?.description ?? ""}
            maxLength={5000}
            aria-invalid={!!errors.fields.description}
          />
          <FieldError>{errors.fields.description}</FieldError>
        </Field>

        <FieldError>{errors.form}</FieldError>
      </FieldGroup>
      <DialogFooter>
        <DialogClose render={<Button variant="outline" />}>Cancel</DialogClose>
        <Button type="submit" disabled={isPending}>
          {isPending ? "Saving…" : "Save goal"}
        </Button>
      </DialogFooter>
    </form>
  );
}
