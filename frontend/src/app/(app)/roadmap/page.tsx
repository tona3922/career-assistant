import type { Metadata } from "next";

import { GoalList } from "@/components/roadmap/goal-list";

export const metadata: Metadata = { title: "Roadmap" };

export default function RoadmapPage() {
  return <GoalList />;
}
