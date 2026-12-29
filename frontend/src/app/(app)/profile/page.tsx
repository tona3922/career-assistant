import type { Metadata } from "next";

import { ExperienceSection } from "@/components/profile/experience-section";
import { ProfileSection } from "@/components/profile/profile-section";

export const metadata: Metadata = { title: "Profile" };

export default function ProfilePage() {
  return (
    <>
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">
          Career profile
        </h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Recommendations will be based on this, so keep it up to date.
        </p>
      </div>
      <ProfileSection />
      <ExperienceSection />
    </>
  );
}
