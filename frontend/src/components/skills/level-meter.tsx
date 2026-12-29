import { levels } from "@/lib/skill-levels";
import { cn } from "@/lib/utils";

/** The level as text, with a bar for quick comparison down a list. */
export function LevelMeter({ level }: { level: number | undefined }) {
  if (level === undefined) {
    return <span className="text-muted-foreground">Not assessed</span>;
  }
  return (
    <span className="flex items-center gap-3">
      <span aria-hidden className="flex gap-1">
        {[1, 2, 3, 4, 5].map((step) => (
          <span
            key={step}
            className={cn(
              "h-1.5 w-5 rounded-full",
              step <= level ? "bg-primary" : "bg-border",
            )}
          />
        ))}
      </span>
      <span className="w-28">
        {level} · {levels[level].name}
      </span>
    </span>
  );
}
