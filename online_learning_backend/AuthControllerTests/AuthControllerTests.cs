using System;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using NUnit.Framework;
using online_learning_portal.Controllers;
using OnlineLearning.Infrastructure.Persistence;
using OnlineLearning.Infrastructure.Persistence.Models;
using OnlineLearning.Domain.Dto;

namespace OnlineLearning.Tests
{
    [TestFixture]
    public class AuthControllerTests
    {
        private ApplicationDbContext GetDbContext()
        {
            var options = new DbContextOptionsBuilder<ApplicationDbContext>()
                .UseInMemoryDatabase(Guid.NewGuid().ToString())
                .Options;

            var context = new ApplicationDbContext(options);

            // Seed with a known employee
            context.Employees.Add(new Employee
            {
                EmployeeId = 1,
                Name = "John Smith",
                Email = "john.smith@neudesic.com",
                Role = "Consultant"
            });

            context.SaveChanges();
            return context;
        }

        [Test]
        public async Task Login_Should_Return_Token_When_Valid_Email()
        {
            var context = GetDbContext();
            var controller = new AuthController(context);

            var request = new LoginRequest
            {
                Email = "john.smith@neudesic.com"
            };

            var result = await controller.Login(request);

            Assert.IsInstanceOf<OkObjectResult>(result);
            var okResult = result as OkObjectResult;
            Assert.NotNull(okResult?.Value);
        }

        [Test]
        public async Task Login_Should_Return_Unauthorized_When_User_Not_Found()
        {
            var context = GetDbContext();
            var controller = new AuthController(context);

            var request = new LoginRequest { Email = "notfound@neudesic.com" };

            var result = await controller.Login(request);

            Assert.IsInstanceOf<UnauthorizedObjectResult>(result);
            var unauthorized = result as UnauthorizedObjectResult;
            Assert.AreEqual("Employee not found.", unauthorized?.Value);
        }

        [Test]
        public async Task Login_Should_Return_BadRequest_When_Email_Missing()
        {
            var context = GetDbContext();
            var controller = new AuthController(context);

            var request = new LoginRequest { Email = "" };

            var result = await controller.Login(request);

            Assert.IsInstanceOf<BadRequestObjectResult>(result);
            var badResult = result as BadRequestObjectResult;
            Assert.AreEqual("Email is required", badResult?.Value);
        }
    }
}
