import type { Progress } from "@/lib/api/roadmap";

/** Progress as text, with a bar for quick comparison down a list. */
export function ProgressBar({ progress }: { progress: Progress }) {
  const { done, total } = progress;
  if (total === 0) {
    return <span className="text-muted-foreground">No activities yet</span>;
  }
  return (
    <span className="flex items-center gap-3">
      <span
        aria-hidden
        className="h-1.5 w-28 overflow-hidden rounded-full bg-border"
      >
        <span
          className="block h-full rounded-full bg-primary"
          style={{ width: `${(done / total) * 100}%` }}
        />
      </span>
      <span className="tabular-nums">
        {done} of {total} done
      </span>
    </span>
  );
}
