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

/** Call the backend through the Next.js proxy. Throws ApiError on failure. */
export async function apiFetch<T>(
  path: `/api/${string}`,
  init?: RequestInit,
): Promise<T> {
  const response = await fetch(path, init);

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

  return (await response.json()) as T;
}
