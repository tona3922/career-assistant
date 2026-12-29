"use client";

import { type FormEvent, type ReactElement, useState } from "react";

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
import { FieldError, FieldGroup } from "@/components/ui/field";
import { formErrors } from "@/lib/api/client";
import { type SkillWithHistory, useAssessSkill } from "@/lib/api/skills";

type Props = { skill: SkillWithHistory; trigger: ReactElement };

export function AssessDialog({ skill, trigger }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={trigger} />
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Assess {skill.name}</DialogTitle>
          <DialogDescription>
            This becomes your current level. Earlier assessments are kept.
          </DialogDescription>
        </DialogHeader>
        <AssessForm skill={skill} onSaved={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}

function AssessForm({
  skill,
  onSaved,
}: {
  skill: SkillWithHistory;
  onSaved: () => void;
}) {
  const assess = useAssessSkill(skill.id);
  const errors = formErrors(assess.error);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const input = readAssessment(new FormData(event.currentTarget));
    if (input) assess.mutate(input, { onSuccess: onSaved });
  }

  return (
    <form method="post" onSubmit={handleSubmit} className="contents">
      <FieldGroup>
        <AssessmentFields
          current={skill.assessments[0]}
          errors={errors.fields}
        />
        <FieldError>{errors.form}</FieldError>
      </FieldGroup>
      <DialogFooter>
        <DialogClose render={<Button variant="outline" />}>Cancel</DialogClose>
        <Button type="submit" disabled={assess.isPending}>
          {assess.isPending ? "Saving…" : "Save assessment"}
        </Button>
      </DialogFooter>
    </form>
  );
}
