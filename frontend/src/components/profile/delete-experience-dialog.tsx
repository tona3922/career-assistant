"use client";

import { Trash2Icon } from "lucide-react";

import { ConfirmDeleteDialog } from "@/components/confirm-delete-dialog";
import { Button } from "@/components/ui/button";
import { type Experience, useDeleteExperience } from "@/lib/api/profile";

export function DeleteExperienceDialog({
  experience,
}: {
  experience: Experience;
}) {
  const remove = useDeleteExperience(experience.id);
  return (
    <ConfirmDeleteDialog
      trigger={
        <Button
          variant="ghost"
          size="icon"
          aria-label={`Delete ${experience.title}`}
        >
          <Trash2Icon />
        </Button>
      }
      title="Delete this role?"
      description={
        <>&ldquo;{experience.title}&rdquo; will be permanently deleted.</>
      }
      mutation={remove}
      onConfirm={() => remove.mutate()}
    />
  );
}
