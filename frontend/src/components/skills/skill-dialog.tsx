"use client";

import { type FormEvent, type ReactElement, useState } from "react";

import { NativeSelect } from "@/components/native-select";
import {
  AssessmentFields,
  readAssessment,
} from "@/components/skills/assessment-fields";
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
import { type ApiError, formErrors } from "@/lib/api/client";
import {
  type NewSkillInput,
  type Skill,
  useCreateSkill,
  useUpdateSkill,
} from "@/lib/api/skills";

const categories = [
  "Frontend",
  "Backend",
  "Database",
  "Distributed systems",
  "DSA",
  "System design",
  "Communication",
];

export function AddSkillDialog({ trigger }: { trigger: ReactElement }) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={trigger} />
      <DialogContent className="max-h-[calc(100svh-2rem)] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Add skill</DialogTitle>
          <DialogDescription>
            Something you have, or want for one of your goals.
          </DialogDescription>
        </DialogHeader>
        <AddSkillForm onSaved={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}

export function EditSkillDialog({
  skill,
  trigger,
}: {
  skill: Skill;
  trigger: ReactElement;
}) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={trigger} />
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Edit skill</DialogTitle>
          <DialogDescription>
            To change the level, add an assessment instead.
          </DialogDescription>
        </DialogHeader>
        <EditSkillForm skill={skill} onSaved={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}

function AddSkillForm({ onSaved }: { onSaved: () => void }) {
  const create = useCreateSkill();
  return (
    <SkillForm
      isPending={create.isPending}
      error={create.error}
      onSubmit={(input) => create.mutate(input, { onSuccess: onSaved })}
    />
  );
}

function EditSkillForm({
  skill,
  onSaved,
}: {
  skill: Skill;
  onSaved: () => void;
}) {
  const update = useUpdateSkill(skill.id);
  return (
    <SkillForm
      skill={skill}
      isPending={update.isPending}
      error={update.error}
      onSubmit={({ name, kind, category }) =>
        update.mutate({ name, kind, category }, { onSuccess: onSaved })
      }
    />
  );
}

/** Includes a first assessment when adding, but not when editing. */
function SkillForm({
  skill,
  isPending,
  error,
  onSubmit,
}: {
  skill?: Skill;
  isPending: boolean;
  error: ApiError | null;
  onSubmit: (input: NewSkillInput) => void;
}) {
  const errors = formErrors(error);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    onSubmit({
      name: String(form.get("name")),
      kind: form.get("kind") === "soft" ? "soft" : "technical",
      category: String(form.get("category")),
      assessment: readAssessment(form),
    });
  }

  return (
    <form method="post" onSubmit={handleSubmit} className="contents">
      <FieldGroup>
        <Field data-invalid={!!errors.fields.name}>
          <FieldLabel htmlFor="name">Name</FieldLabel>
          <Input
            id="name"
            name="name"
            defaultValue={skill?.name}
            placeholder="PostgreSQL"
            required
            maxLength={200}
            aria-invalid={!!errors.fields.name}
          />
          <FieldError>{errors.fields.name}</FieldError>
        </Field>

        <div className="grid gap-5 sm:grid-cols-2">
          <Field>
            <FieldLabel htmlFor="kind">Kind</FieldLabel>
            <NativeSelect
              id="kind"
              name="kind"
              defaultValue={skill?.kind ?? "technical"}
            >
              <option value="technical">Technical</option>
              <option value="soft">Soft skill</option>
            </NativeSelect>
          </Field>

          <Field data-invalid={!!errors.fields.category}>
            <FieldLabel htmlFor="category">Category (optional)</FieldLabel>
            <Input
              id="category"
              name="category"
              list="skill-categories"
              autoComplete="off"
              defaultValue={skill?.category ?? ""}
              maxLength={200}
              aria-invalid={!!errors.fields.category}
            />
            <datalist id="skill-categories">
              {categories.map((category) => (
                <option key={category} value={category} />
              ))}
            </datalist>
            <FieldError>{errors.fields.category}</FieldError>
          </Field>
        </div>

        {!skill && <AssessmentFields optional errors={errors.fields} />}
        <FieldError>{errors.form}</FieldError>
      </FieldGroup>
      <DialogFooter>
        <DialogClose render={<Button variant="outline" />}>Cancel</DialogClose>
        <Button type="submit" disabled={isPending}>
          {isPending ? "Saving…" : "Save skill"}
        </Button>
      </DialogFooter>
    </form>
  );
}
