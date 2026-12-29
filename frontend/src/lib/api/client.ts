/** The error shape every backend endpoint returns (see backend/app/core/errors.py). */
type ErrorBody = {
  error: {
    code: string;
    message: string;
    details: { field: (string | number)[]; message: string; type: string }[];
    request_id: string | null;
  };
};

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly details: ErrorBody["error"]["details"] = [],
    readonly requestId: string | null = null,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

function isErrorBody(body: unknown): body is ErrorBody {
  return (
    typeof body === "object" &&
    body !== null &&
    "error" in body &&
    typeof body.error === "object" &&
    body.error !== null
  );
}

type ApiOptions = {
  method?: "GET" | "POST" | "PUT" | "DELETE";
  json?: unknown;
  signal?: AbortSignal;
};

/** Call the backend through the Next.js proxy. Throws ApiError on failure. */
export async function apiFetch<T>(
  path: `/api/${string}`,
  { method, json, signal }: ApiOptions = {},
): Promise<T> {
  const response = await fetch(path, {
    method,
    signal,
    ...(json !== undefined && {
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(json),
    }),
  });

  if (!response.ok) {
    const body: unknown = await response.json().catch(() => null);
    if (isErrorBody(body)) {
      const { code, message, details, request_id } = body.error;
      throw new ApiError(response.status, code, message, details, request_id);
    }
    // Not our format, so it came from the proxy: the backend is probably down.
    throw new ApiError(
      response.status,
      "backend_unreachable",
      "Could not reach the backend.",
    );
  }

  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

/** Split an error into messages per form field and one for the whole form. */
export function formErrors(error: ApiError | null) {
  const fields: Record<string, string> = {};
  let form: string | undefined;

  for (const { field, message } of error?.details ?? []) {
    // field looks like ["body", "title"] or ["body", "assessment", "level"],
    // or just ["body"] for a whole-form rule. Forms use the last part.
    const text = message.replace(/^Value error, /, "");
    if (field.length > 1) fields[String(field.at(-1))] = text;
    else form = text;
  }
  if (error && !form && Object.keys(fields).length === 0) form = error.message;

  return { fields, form };
}
