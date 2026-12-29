import { BackendStatus } from "@/components/backend-status";
import { ProfileSummary } from "@/components/profile/profile-summary";

export default function HomePage() {
  return (
    <>
      <h1 className="text-2xl font-semibold tracking-tight">Home</h1>
      <ProfileSummary />
      <BackendStatus />
    </>
  );
}
