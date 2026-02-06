using System.Security.Cryptography.X509Certificates;
using System.Text.Json;
using FirebaseAdmin;
using Google.Apis.Auth.OAuth2;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.SignalR;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;
using Microsoft.OpenApi.Models;
using online_learning_portal.Extensions;
using OnlineLearning.Application.Hubs;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Application.Services;
using OnlineLearning.Infrastructure.Persistence;


var builder = WebApplication.CreateBuilder(args);

builder.Services.AddApplication();
builder.Services.AddControllers();
builder.Services.AddMemoryCache();
builder.Services.AddSignalR();


builder.Services.AddScoped<IPracticeService, PracticeService>();
builder.Services.AddScoped<ISkillService, SkillService>();
builder.Services.AddScoped<IAssignmentService, AssignmentService>();
builder.Services.AddScoped<ISubmissionService, SubmissionService>();
builder.Services.AddScoped<IQuestionService, QuestionService>();
builder.Services.AddScoped<IGradeSummaryService, GradeSummaryService>();
builder.Services.AddScoped<IReviewService, ReviewService>();
builder.Services.AddScoped<IConsultantNotificationService, ConsultantNotificationService>();
builder.Services.AddScoped<IUserService, UserService>();
builder.Services.AddScoped<IFirebaseAuthService, FirebaseAuthService>();
builder.Services.AddScoped<IReviewerService, ReviewerService>();
builder.Services.AddScoped<ISmeNotificationService, SmeNotificationService>();


builder.Services.AddDbContext<ApplicationDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("DefaultConnection")));

builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowAll", policy =>
        policy.AllowAnyOrigin()
              .AllowAnyHeader()
              .AllowAnyMethod());
});

var serviceAccountPath = builder.Configuration["Firebase:ServiceAccountPath"]
                         ?? "Extensions/firebase-service-account.json";

if (FirebaseApp.DefaultInstance == null)
{
    FirebaseApp.Create(new AppOptions
    {
        Credential = GoogleCredential.FromFile(serviceAccountPath)
    });
}

var firebaseProjectId = builder.Configuration["Firebase:ProjectId"];
if (string.IsNullOrWhiteSpace(firebaseProjectId))
    throw new InvalidOperationException("Firebase:ProjectId missing in appsettings.json.");

builder.Services
    .AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.Authority = $"https://securetoken.google.com/{firebaseProjectId}";
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuer = true,
            ValidIssuer = $"https://securetoken.google.com/{firebaseProjectId}",
            ValidateAudience = true,
            ValidAudience = firebaseProjectId,
            ValidateLifetime = true,
            IssuerSigningKeyResolver = (token, securityToken, kid, parameters) =>
            {
                using var httpClient = new HttpClient();
                var keysJson = httpClient
                    .GetStringAsync("https://www.googleapis.com/service_accounts/v1/metadata/x509/securetoken@system.gserviceaccount.com")
                    .Result;
                var keys = JsonSerializer.Deserialize<Dictionary<string, string>>(keysJson)!;
                if (!keys.TryGetValue(kid, out var certString))
                    throw new SecurityTokenInvalidSigningKeyException($"Firebase key not found for kid: {kid}");
                using var cert = new X509Certificate2(System.Text.Encoding.UTF8.GetBytes(certString));
                var rsa = cert.GetRSAPublicKey();
                return new[] { new RsaSecurityKey(rsa!) };
            }
        };

        options.Events = new JwtBearerEvents
        {
            OnTokenValidated = context =>
            {
                var identity = context.Principal?.Identity as System.Security.Claims.ClaimsIdentity;
                if (identity != null)
                {
                    var roleClaim = context.Principal.FindFirst("role")?.Value ?? "consultant";
                    identity.AddClaim(new System.Security.Claims.Claim("role", roleClaim));
                }
                return Task.CompletedTask;
            },
            OnAuthenticationFailed = ctx => Task.CompletedTask
        };
    });

builder.Services.AddAuthorization(options =>
{
    options.AddPolicy("AdminOnly", policy => policy.RequireClaim("role", "admin"));
    options.AddPolicy("SmeOrAdmin", policy => policy.RequireClaim("role", "sme", "admin"));
    options.AddPolicy("LeadOrAdmin", policy => policy.RequireClaim("role", "lead", "admin"));
    options.AddPolicy("ConsultantOrAbove", policy => policy.RequireClaim("role", "consultant", "sme", "lead", "admin"));
});

builder.Services.AddApiVersioning(options =>
{
    options.DefaultApiVersion = new ApiVersion(1, 0);
    options.AssumeDefaultVersionWhenUnspecified = true;
    options.ReportApiVersions = true;
});
builder.Services.AddVersionedApiExplorer(options =>
{
    options.GroupNameFormat = "'v'VVV";
    options.SubstituteApiVersionInUrl = true;
});

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(options =>
{
    options.SwaggerDoc("v1", new OpenApiInfo
    {
        Title = "Online Learning API",
        Version = "v1",
        Description = "Online Learning Portal API (Firebase RBAC Enabled)"
    });

    options.AddSecurityDefinition("Bearer", new OpenApiSecurityScheme
    {
        Description = "Enter 'Bearer' Firebase ID token.",
        Name = "Authorization",
        In = ParameterLocation.Header,
        Type = SecuritySchemeType.Http,
        Scheme = "bearer",
        BearerFormat = "JWT"
    });

    options.AddSecurityRequirement(new OpenApiSecurityRequirement
    {
        {
            new OpenApiSecurityScheme
            {
                Reference = new OpenApiReference { Type = ReferenceType.SecurityScheme, Id = "Bearer" }
            },
            Array.Empty<string>()
        }
    });
});

var app = builder.Build();

app.UseSwagger();
app.UseSwaggerUI(c =>
{
    c.SwaggerEndpoint("/swagger/v1/swagger.json", "Online Learning API v1");
    c.RoutePrefix = "swagger";
    c.ConfigObject.AdditionalItems["persistAuthorization"] = true;
});

app.UseHttpsRedirection();
app.UseCors("AllowAll");
app.UseAuthentication();
app.UseAuthorization();

app.MapControllers();
app.MapHub<ConsultantNotificationHub>("/notificationHub");
app.MapHub<SmeNotificationHub>("/SmenotificationHub");
SmeNotificationHub.ConfigureHubContext(app.Services.GetRequiredService<IHubContext<SmeNotificationHub>>());

app.Run();