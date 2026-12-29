"use client";

import { useState } from "react";

import { NativeSelect } from "@/components/native-select";
import {
  Field,
  FieldDescription,
  FieldError,
  FieldLabel,
} from "@/components/ui/field";
import { Textarea } from "@/components/ui/textarea";
import type { Assessment, AssessmentInput } from "@/lib/api/skills";
import { confidences, levels } from "@/lib/skill-levels";

type Props = {
  current?: Assessment;
  /** Adds a "Not assessed yet" choice. */
  optional?: boolean;
  errors: Record<string, string>;
};

export function AssessmentFields({ current, optional, errors }: Props) {
  const [level, setLevel] = useState(String(current?.level ?? ""));
  // Without a level there is no assessment, so don't collect details for one.
  const hasLevel = level !== "";

  return (
    <>
      <div className="grid gap-5 sm:grid-cols-2">
        <Field data-invalid={!!errors.level}>
          <FieldLabel htmlFor="level">Level</FieldLabel>
          <NativeSelect
            id="level"
            name="level"
            required={!optional}
            value={level}
            onChange={(event) => setLevel(event.target.value)}
            aria-invalid={!!errors.level}
          >
            <option value="" disabled={!optional}>
              {optional ? "Not assessed yet" : "Choose a level"}
            </option>
            {levels.map(({ name, meaning }, index) => (
              <option key={name} value={index}>
                {index} · {name}: {meaning}
              </option>
            ))}
          </NativeSelect>
          <FieldError>{errors.level}</FieldError>
        </Field>

        {hasLevel && (
          <Field data-invalid={!!errors.confidence}>
            <FieldLabel htmlFor="confidence">
              How sure are you of this level?
            </FieldLabel>
            <NativeSelect
              id="confidence"
              name="confidence"
              defaultValue={current?.confidence ?? 3}
              aria-invalid={!!errors.confidence}
            >
              {confidences.map((name, index) => (
                <option key={name} value={index + 1}>
                  {index + 1} · {name}
                </option>
              ))}
            </NativeSelect>
            <FieldError>{errors.confidence}</FieldError>
          </Field>
        )}
      </div>

      {hasLevel && (
        <Field data-invalid={!!errors.evidence}>
          <FieldLabel htmlFor="evidence">Evidence (optional)</FieldLabel>
          <Textarea
            id="evidence"
            name="evidence"
            maxLength={5000}
            placeholder="Built the login module with FastAPI and wrote its tests."
            aria-invalid={!!errors.evidence}
          />
          <FieldDescription>
            Something you did that shows this level.
          </FieldDescription>
          <FieldError>{errors.evidence}</FieldError>
        </Field>
      )}
    </>
  );
}

/** Read the fields above, or null when no level was chosen. */
export function readAssessment(form: FormData): AssessmentInput | null {
  const level = String(form.get("level") ?? "");
  if (level === "") return null;
  return {
    level: Number(level),
    confidence: Number(form.get("confidence")),
    evidence: String(form.get("evidence")),
  };
}
