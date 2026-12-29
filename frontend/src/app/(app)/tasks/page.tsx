import type { Metadata } from "next";

import { TaskList } from "@/components/jira/task-list";

export const metadata: Metadata = { title: "Jira tasks" };

export default function TasksPage() {
  return <TaskList />;
}
