import { BackendStatus } from "@/components/backend-status";

export default function HomePage() {
  return (
    <main className="mx-auto max-w-2xl space-y-6 px-6 py-16">
      <h1 className="text-2xl font-semibold">Career Assistant</h1>
      <BackendStatus />
    </main>
  );
}
