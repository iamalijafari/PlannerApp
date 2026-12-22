using Planner.Domain.Entities;

namespace Planner.Application.Interfaces.Repositories;

public interface IDailyPlanRepository
{
    Task<DailyPlan> GetByIdAsync(Guid id);
    Task<IEnumerable<DailyPlan>> GetAllByWeeklyPlanIdAsync(Guid weeklyPlanId);
    Task AddAsync(DailyPlan plan);
    Task<bool> EditScheduleAsync(Guid id, string title, DateTime dueDate);
    Task<bool> MarkCompletedAsync(Guid id);
    Task UpdateAsync(DailyPlan plan);
    Task DeleteAsync(Guid id);
    Task SaveChangesAsync();
}