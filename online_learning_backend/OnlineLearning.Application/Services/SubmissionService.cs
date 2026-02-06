using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Enums;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;

namespace OnlineLearning.Application.Services
{
    public class SubmissionService : ISubmissionService
    {
        private readonly ApplicationDbContext _context;

        public SubmissionService(ApplicationDbContext context)
        {
            _context = context;
        }

        private static SubmissionStatus ParseSubmissionStatus(string? status)
        {
            if (string.IsNullOrEmpty(status))
                return SubmissionStatus.ReadyforReview;

            return Enum.TryParse<SubmissionStatus>(status, ignoreCase: true, out var value)
                ? value
                : SubmissionStatus.ReadyforReview;
        }

        public async Task<IEnumerable<SubmissionDto>> GetSubmissionsByEmployee(Guid employeeId)
        {
            var result = await _context.AssignmentSubmissions
                .Include(s => s.Assignment)
                .Where(s => s.SubmittedBy == employeeId)
                .OrderByDescending(s => s.SubmittedAt)
                .Select(s => new SubmissionDto
                {
                    SubmissionId = s.SubmissionId,
                    Title = s.Assignment.Title,
                    Type = s.Assignment.Type,
                    SubmittedAt = s.SubmittedAt ?? DateTime.Now,
                    Status = ParseSubmissionStatus(s.Status)
                })
                .ToListAsync();

            return result;
        }

        public async Task<Guid> CreateSubmissionAsync(CreateSubmissionDto dto)
        {
            var submission = new AssignmentSubmission
            {
                SubmissionId = Guid.NewGuid(),
                AssignmentId = dto.AssignmentId,
                SubmittedBy = dto.EmployeeId,
                Status = dto.Status.ToString(),
                SubmittedAt = DateTime.Now
            };

            _context.AssignmentSubmissions.Add(submission);
            await _context.SaveChangesAsync();

            foreach (var r in dto.Responses)
            {
                var response = new Response
                {
                    ResponseId = Guid.NewGuid(),
                    SubmissionId = submission.SubmissionId,
                    QuestionId = r.QuestionId,
                    SelectedOption = r.SelectedOption,
                    ResponseText = r.ResponseText,
                    GitHubUrl = r.GitHubUrl,
                    Notes = r.Notes,
                    CreatedAt = DateTime.Now,
                    CreatedBy = dto.EmployeeId
                };

                _context.Responses.Add(response);
            }

            await _context.SaveChangesAsync();

            return submission.SubmissionId;
        }

        public async Task<IEnumerable<SubmissionDto>> GetSubmissionsByStatusAsync(SubmissionStatus? status = null)
        {
            var query = _context.AssignmentSubmissions
                .AsNoTracking()
                .Include(s => s.Assignment)
                .AsQueryable();

            if (status.HasValue)
                query = query.Where(s => s.Status == status.Value.ToString());

            var submissions = await query
                .OrderByDescending(s => s.SubmittedAt)
                .Select(s => new
                {
                    s.SubmissionId,
                    AssignmentTitle = s.Assignment != null ? s.Assignment.Title : "Untitled",
                    AssignmentType = s.Assignment != null ? s.Assignment.Type : "N/A",
                    s.SubmittedBy,
                    s.SubmittedAt,
                    s.Status
                })
                .ToListAsync();

            var result = submissions.Select(s => new SubmissionDto
            {
                SubmissionId = s.SubmissionId,
                Title = s.AssignmentTitle,
                Type = s.AssignmentType,
                SubmittedBy = s.SubmittedBy ?? Guid.Empty,
                SubmittedAt = s.SubmittedAt ?? DateTime.MinValue,
                Status = Enum.TryParse<SubmissionStatus>(s.Status, true, out var parsedStatus)
                    ? parsedStatus
                    : SubmissionStatus.ReadyforReview
            });

            return result;
        }

    }
}
