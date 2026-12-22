import { apiRequest } from "@/services/api-client";
import { createPlanLevelApi } from "./plan-level-api-factory";

export const yearlyPlanApi = createPlanLevelApi("yearlyplan", "goalId");
export const monthlyPlanApi = createPlanLevelApi("monthlyplan", "yearlyPlanId");
export const weeklyPlanApi = createPlanLevelApi("weeklyplan", "monthlyPlanId");
export const dailyPlanApi = createPlanLevelApi("dailyplan", "weeklyPlanId");

export function editDailySchedule(id: string, title: string, dueDate: string) {
  return apiRequest<boolean>(`/dailyplan/${id}/schedule`, {
    method: "PATCH",
    body: JSON.stringify({title, dueDate}),
  });
}
