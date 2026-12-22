import { Suspense } from "react";
import Dashboard from "@/features/reports/components/Dashboard";

export default function DashboardPage() {
  return (
    <Suspense>
      <Dashboard />
    </Suspense>
  );
}
