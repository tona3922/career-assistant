"use client";

import type { ReactElement, ReactNode } from "react";

import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { FieldError } from "@/components/ui/field";

type Props = {
  trigger: ReactElement;
  title: string;
  description: ReactNode;
  /** The delete mutation. Its error and progress show in the dialog. */
  mutation: { isPending: boolean; error: Error | null; reset: () => void };
  onConfirm: () => void;
};

/** Stays open until the deleted item, and this dialog with it, disappears. */
export function ConfirmDeleteDialog({
  trigger,
  title,
  description,
  mutation,
  onConfirm,
}: Props) {
  return (
    <AlertDialog onOpenChange={() => mutation.reset()}>
      <AlertDialogTrigger render={trigger} />
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>{title}</AlertDialogTitle>
          <AlertDialogDescription>{description}</AlertDialogDescription>
        </AlertDialogHeader>
        <FieldError>{mutation.error?.message}</FieldError>
        <AlertDialogFooter>
          <AlertDialogCancel>Cancel</AlertDialogCancel>
          <AlertDialogAction
            variant="destructive"
            onClick={onConfirm}
            disabled={mutation.isPending}
          >
            {mutation.isPending ? "Deleting…" : "Delete"}
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}
