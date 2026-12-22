using Microsoft.AspNetCore.Mvc;
using NSubstitute;
using Planner.Api.Controllers;
using Planner.Api.DTOs.Responses.Utility;
using Planner.Application.DTOs.DailyPlan;
using Planner.Application.DTOs.Utility;
using Planner.Application.Enumerations;
using Planner.Application.Interfaces.Services;

namespace Planner.UnitTests;

public class DailyPlanControllerTests
{
    [Fact]
    public async Task EditSchedule_MissingDueDate_ReturnsStructuredInvalidInputWithoutCallingService()
    {
        var service = Substitute.For<IDailyPlanService>();
        var controller = new DailyPlanController(service);

        var action = await controller.EditSchedule(Guid.NewGuid(), new EditDailyPlanScheduleDto("Keep title", null));

        var response = Assert.IsType<OkObjectResult>(action);
        var envelope = Assert.IsType<ResponseModel<bool>>(response.Value);
        Assert.False(envelope.Success);
        Assert.Equal(MessageKey.Invalid_Input, envelope.MessageKey);
        await service.DidNotReceiveWithAnyArgs().EditScheduleAsync(default, default!);
    }
}
