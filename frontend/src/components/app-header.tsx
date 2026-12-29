"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { Button, buttonVariants } from "@/components/ui/button";
import { type User, useLogout } from "@/lib/api/auth";
import { cn } from "@/lib/utils";

const links = [
  { href: "/", label: "Home" },
  { href: "/tasks", label: "Tasks" },
  { href: "/profile", label: "Profile" },
  { href: "/skills", label: "Skills" },
  { href: "/roadmap", label: "Roadmap" },
];

export function AppHeader({ user }: { user: User }) {
  const pathname = usePathname();
  const logout = useLogout();

  return (
    <header className="border-b bg-background">
      <div className="mx-auto flex max-w-3xl flex-wrap items-center gap-x-4 gap-y-2 px-4 py-3">
        <span className="font-semibold">Career Assistant</span>
        <nav aria-label="Main" className="flex gap-1">
          {links.map(({ href, label }) => {
            const active =
              pathname === href || pathname.startsWith(`${href}/`);
            return (
              <Link
                key={href}
                href={href}
                aria-current={active ? "page" : undefined}
                className={cn(
                  buttonVariants({ variant: "ghost" }),
                  active ? "bg-muted" : "text-muted-foreground",
                )}
              >
                {label}
              </Link>
            );
          })}
        </nav>
        {/* The email shortens to fit; on phones the group moves to a new line. */}
        <div className="flex min-w-0 flex-1 basis-32 items-center justify-end gap-3">
          <span className="hidden truncate text-sm text-muted-foreground sm:block">
            {user.email}
          </span>
          <Button
            variant="outline"
            onClick={() => logout.mutate()}
            disabled={logout.isPending}
          >
            Log out
          </Button>
        </div>
        {logout.error && (
          <p role="alert" className="w-full text-sm text-destructive">
            {logout.error.message}
          </p>
        )}
      </div>
    </header>
  );
}
