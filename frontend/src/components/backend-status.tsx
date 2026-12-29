"use client";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardAction,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useBackendHealth } from "@/lib/api/health";
import { cn } from "@/lib/utils";

export function BackendStatus() {
  const { isPending, isFetching, error, refetch } = useBackendHealth();

  let message = "Backend and database are connected.";
  if (isPending) message = "Checking the backend…";
  else if (error) message = error.message;

  return (
    <Card>
      <CardHeader>
        <CardTitle>System status</CardTitle>
        <CardDescription
          role="status"
          className={cn(error && "text-destructive")}
        >
          {message}
        </CardDescription>
        <CardAction>
          <Button
            variant="outline"
            onClick={() => void refetch()}
            disabled={isFetching}
          >
            Check again
          </Button>
        </CardAction>
      </CardHeader>
    </Card>
  );
}
