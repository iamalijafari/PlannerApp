using Microsoft.AspNetCore.Mvc;
using Planner.Application.Interfaces.Services;
using Planner.Application.DTOs.DailyPlan;
using Planner.Application.DTOs.Utility;
using Planner.Application.Enumerations;
using Planner.Api.Mappers.DailyPlan;
using Planner.Api.Mappers.General;
using Planner.Api.DTOs.Requests.DailyPlan;

namespace Planner.Api.Controllers;

/// <summary>
/// Manages daily plans that belong to a weekly plan.
/// </summary>
[ApiController]
[Route("api/[controller]")]
public class DailyPlanController : ControllerBase
{
    private readonly IDailyPlanService dailyPlanService;

    public DailyPlanController(IDailyPlanService dailyPlanService)
    {
        this.dailyPlanService = dailyPlanService;
    }

    /// <summary>Returns a weekly plan's daily plans ordered by due date.</summary>
    [HttpGet("by-weekly-plan/{weeklyPlanId}")]
    public async Task<IActionResult> GetAllByWeeklyPlanId(Guid weeklyPlanId)
    {
        ServiceResult<IEnumerable<DailyPlanDto>> result = await dailyPlanService.GetAllByWeeklyPlanIdAsync(weeklyPlanId);
        return Ok(result.ToResponseModel());
    }

    /// <summary>Returns one daily plan by its identifier.</summary>
    [HttpGet("{id}")]
    public async Task<IActionResult> Get(Guid id)
    {
        ServiceResult<DailyPlanDto> result = await dailyPlanService.GetByIdAsync(id);
        return Ok(result.ToResponseModel());
    }

    /// <summary>Creates a daily plan.</summary>
    [HttpPost]
    public async Task<IActionResult> Create([FromBody] CreateDailyPlanRequestModel dto)
    {
        ServiceResult<DailyPlanDto> result = await dailyPlanService.CreateAsync(dto.ToDto());
        return Ok(result.ToResponseModel());
    }

    /// <summary>Changes only the title and due date of an existing daily plan.</summary>
    [HttpPatch("{id}/schedule")]
    public async Task<IActionResult> EditSchedule(Guid id, [FromBody] EditDailyPlanScheduleDto dto)
    {
        if (!ModelState.IsValid || dto is null || dto.DueDate is null)
        {
            ServiceResult<bool> invalid = new();
            invalid.SetError(MessageKey.Invalid_Input);
            return Ok(invalid.ToResponseModel());
        }

        var result = await dailyPlanService.EditScheduleAsync(id, dto);
        return Ok(result.ToResponseModel());
    }

    /// <summary>Updates a daily plan.</summary>
    [HttpPut("{id}")]
    public async Task<IActionResult> Update(Guid id, [FromBody] UpdateDailyPlanDto dto)
    {
        var updatedDto = new UpdateDailyPlanDto(id, dto.Title, dto.Description, dto.DueDate, dto.IsCompleted);
        ServiceResult<bool> result = await dailyPlanService.UpdateAsync(updatedDto);
        return Ok(result.ToResponseModel());
    }

    /// <summary>Deletes a daily plan.</summary>
    [HttpDelete("{id}")]
    public async Task<IActionResult> Delete(Guid id)
    {
        ServiceResult<bool> result = await dailyPlanService.DeleteAsync(id);
        return Ok(result.ToResponseModel());
    }

    /// <summary>Marks a daily plan as completed.</summary>
    [HttpPut("{id}/complete")]
    public async Task<IActionResult> Complete(Guid id)
    {
        ServiceResult<bool> result = await dailyPlanService.CompleteAsync(id);
        return Ok(result.ToResponseModel());
    }
}
