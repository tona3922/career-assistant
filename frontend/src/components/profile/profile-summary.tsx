"use client";

import Link from "next/link";

import { LoadError } from "@/components/load-error";
import { buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardAction,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useProfile } from "@/lib/api/profile";

export function ProfileSummary() {
  const { data: profile, error, refetch } = useProfile();

  if (profile === undefined) {
    return error ? (
      <LoadError
        title="Couldn't load your profile"
        message={error.message}
        onRetry={() => void refetch()}
      />
    ) : (
      <Skeleton className="h-20 w-full" />
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          {profile ? profile.career_direction : "Set up your career profile"}
        </CardTitle>
        <CardDescription>
          {profile
            ? `${profile.planning_horizon_months}-month plan · ${profile.weekly_minutes / 60} hours a week`
            : "Tell the assistant where you want to go and how much time you have."}
        </CardDescription>
        <CardAction>
          <Link
            href="/profile"
            className={buttonVariants({
              variant: profile ? "outline" : "default",
            })}
          >
            {profile ? "Edit profile" : "Get started"}
          </Link>
        </CardAction>
      </CardHeader>
    </Card>
  );
}
