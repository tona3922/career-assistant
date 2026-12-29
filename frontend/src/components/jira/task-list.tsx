"use client";

import { RefreshCwIcon } from "lucide-react";

import { LoadError } from "@/components/load-error";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { type JiraTask, useJiraTasks } from "@/lib/api/jira";
import { formatDate, today } from "@/lib/dates";
import { cn } from "@/lib/utils";

export function TaskList() {
  const { data, error, refetch, isFetching } = useJiraTasks();

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">Jira tasks</h1>
        <Button
          variant="outline"
          onClick={() => void refetch()}
          disabled={isFetching}
        >
          <RefreshCwIcon
            data-icon="inline-start"
            className={cn(isFetching && "animate-spin")}
          />
          Refresh
        </Button>
      </div>

      {error?.code === "jira_not_configured" ? (
        <SetupSteps />
      ) : error ? (
        <LoadError
          title="Couldn't load your Jira tasks"
          message={error.message}
          onRetry={() => void refetch()}
        />
      ) : data ? (
        <Tasks tasks={data.tasks} hasMore={data.has_more} />
      ) : (
        <Skeleton className="h-48 w-full" />
      )}
    </>
  );
}

function Tasks({ tasks, hasMore }: { tasks: JiraTask[]; hasMore: boolean }) {
  if (tasks.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        No open tasks are assigned to you.
      </p>
    );
  }
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <h2>Assigned to you</h2>
        </CardTitle>
        <CardDescription>
          Highest priority first, then earliest due date.
          {hasMore &&
            ` These are the first ${tasks.length}. Open Jira to see the rest.`}
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ol className="divide-y">
          {tasks.map((task) => (
            <TaskRow key={task.key} task={task} />
          ))}
        </ol>
      </CardContent>
    </Card>
  );
}

function TaskRow({ task }: { task: JiraTask }) {
  // Both are "YYYY-MM-DD", so comparing the text compares the dates.
  const overdue = task.due_on !== null && task.due_on < today();
  return (
    <li className="flex flex-wrap items-start justify-between gap-x-4 gap-y-1 py-3 first:pt-0 last:pb-0">
      <div className="min-w-0 flex-1 basis-64 wrap-break-word">
        <a
          href={task.url}
          target="_blank"
          rel="noreferrer"
          className="font-medium underline-offset-4 hover:underline"
        >
          {task.title}
        </a>
        <p className="text-muted-foreground">
          {[task.key, task.project, task.type].join(" · ")}
        </p>
      </div>
      <div className="sm:text-right">
        <p>
          {task.priority ?? "No priority"}
          <span
            className={cn(
              task.status_category === "todo" && "text-muted-foreground",
            )}
          >
            {" "}
            · {task.status}
          </span>
        </p>
        {task.due_on && (
          <p className={overdue ? "text-destructive" : "text-muted-foreground"}>
            {overdue ? "Overdue, was due" : "Due"} {formatDate(task.due_on)}
          </p>
        )}
      </div>
    </li>
  );
}

function SetupSteps() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <h2>Connect Jira</h2>
        </CardTitle>
        <CardDescription>
          Check first that your employer allows this app to read your tasks.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ol className="list-decimal space-y-2 pl-5">
          <li>
            In your Atlassian account settings, create an API token with the
            scopes <code>read:jira-work</code> and <code>read:jira-user</code>{" "}
            only.
          </li>
          <li>
            Add <code>JIRA_SITE_URL</code>, <code>JIRA_CLOUD_ID</code>,{" "}
            <code>JIRA_EMAIL</code>, and <code>JIRA_API_TOKEN</code> to{" "}
            <code>backend/.env</code>. The README explains each one.
          </li>
          <li>Restart the backend, then press Refresh.</li>
        </ol>
      </CardContent>
    </Card>
  );
}
