using Microsoft.EntityFrameworkCore;
using OnlineLearning.Infrastructure.Models;
using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Persistence
{
    public partial class ApplicationDbContext : DbContext
    {
        public ApplicationDbContext()
        {
        }

        public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
            : base(options)
        {
        }

        public virtual DbSet<AssignedSubmission> AssignedSubmissions { get; set; }

        public virtual DbSet<Assignment> Assignments { get; set; }

        public virtual DbSet<AssignmentReviewer> AssignmentReviewers { get; set; }

        public virtual DbSet<AssignmentSubmission> AssignmentSubmissions { get; set; }

        public virtual DbSet<Employee> Employees { get; set; }

        public virtual DbSet<Notification> Notifications { get; set; }

        public virtual DbSet<Option> Options { get; set; }

        public virtual DbSet<Practice> Practices { get; set; }

        public virtual DbSet<QuestionAssignmentMapping> QuestionAssignmentMappings { get; set; }

        public virtual DbSet<QuestionsMaster> QuestionsMasters { get; set; }

        public virtual DbSet<Response> Responses { get; set; }

        public virtual DbSet<ResponseReview> ResponseReviews { get; set; }

        public virtual DbSet<Skill> Skills { get; set; }

        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {
            modelBuilder.Entity<AssignedSubmission>(entity =>
            {
                entity.Property(e => e.AssignedSubmissionId).HasDefaultValueSql("(newid())");

                entity.HasOne(d => d.AssignmentReviewer).WithMany(p => p.AssignedSubmissions)
                    .HasForeignKey(d => d.AssignmentReviewerId)
                    .OnDelete(DeleteBehavior.ClientSetNull)
                    .HasConstraintName("FK_AssignedSubmissions_AssignmentReviewer");

                entity.HasOne(d => d.Submission).WithMany(p => p.AssignedSubmissions)
                    .HasForeignKey(d => d.SubmissionId)
                    .OnDelete(DeleteBehavior.ClientSetNull)
                    .HasConstraintName("FK_AssignedSubmissions_Submission");
            });

            modelBuilder.Entity<Assignment>(entity =>
            {
                entity.HasKey(e => e.AssignmentId).HasName("PK__Assignme__32499E7770DCFA36");

                entity.HasIndex(e => e.SkillId, "IX_Assignments_SkillId");

                entity.Property(e => e.AssignmentId).HasDefaultValueSql("(newid())");
                entity.Property(e => e.Type).HasMaxLength(50);

                entity.HasOne(d => d.AssignmentReviewerNavigation).WithMany(p => p.AssignmentAssignmentReviewerNavigations)
                    .HasForeignKey(d => d.AssignmentReviewer)
                    .HasConstraintName("FK__Assignmen__Assig__11158940");

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.AssignmentCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__Assignmen__Creat__1209AD79");

                entity.HasOne(d => d.Skill).WithMany(p => p.Assignments)
                    .HasForeignKey(d => d.SkillId)
                    .HasConstraintName("FK__Assignmen__Skill__10216507");

                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.AssignmentUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__Assignmen__Updat__12FDD1B2");
            });

            modelBuilder.Entity<AssignmentReviewer>(entity =>
            {
                entity.HasKey(e => e.AssignmentReviewerId).HasName("PK__Assignme__7248C7A80EF32251");

                entity.Property(e => e.AssignmentReviewerId).HasDefaultValueSql("(newid())");

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.AssignmentReviewerCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__Assignmen__Creat__18B6AB08");

                entity.HasOne(d => d.Reviewer).WithMany(p => p.AssignmentReviewerReviewers)
                    .HasForeignKey(d => d.ReviewerId)
                    .HasConstraintName("FK__Assignmen__Revie__17C286CF");

                entity.HasOne(d => d.Skill).WithMany(p => p.AssignmentReviewers)
                    .HasForeignKey(d => d.SkillId)
                    .HasConstraintName("FK__Assignmen__Skill__16CE6296");

                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.AssignmentReviewerUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__Assignmen__Updat__19AACF41");
            });

            modelBuilder.Entity<AssignmentSubmission>(entity =>
            {
                entity.HasKey(e => e.SubmissionId).HasName("PK__Assignme__449EE1256686D8B7");

                entity.Property(e => e.SubmissionId).ValueGeneratedNever();
                entity.Property(e => e.Status).HasMaxLength(20);

                entity.HasOne(d => d.Assignment).WithMany(p => p.AssignmentSubmissions)
                    .HasForeignKey(d => d.AssignmentId)
                    .HasConstraintName("FK__Assignmen__Assig__2EA5EC27");

                entity.HasOne(d => d.SubmittedByNavigation).WithMany(p => p.AssignmentSubmissions)
                    .HasForeignKey(d => d.SubmittedBy)
                    .HasConstraintName("FK__Assignmen__Submi__2F9A1060");
            });

            modelBuilder.Entity<Employee>(entity =>
            {
                entity.HasKey(e => e.EmployeeId).HasName("PK__Employee__7AD04F1184E85204");

                entity.Property(e => e.EmployeeId).HasDefaultValueSql("(newid())");
                entity.Property(e => e.Email).HasMaxLength(255);
                entity.Property(e => e.Name).HasMaxLength(255);
                entity.Property(e => e.Role).HasMaxLength(100);
            });

            modelBuilder.Entity<Notification>(entity =>
            {
                entity.HasKey(e => e.NotificationId).HasName("PK__Notifica__20CF2E12F7732458");

                entity.Property(e => e.NotificationId).ValueGeneratedNever();
                entity.Property(e => e.CreatedAt).HasDefaultValueSql("(sysutcdatetime())");
                entity.Property(e => e.Type).HasMaxLength(50);

                entity.HasOne(d => d.Employee).WithMany(p => p.Notifications)
                    .HasForeignKey(d => d.EmployeeId)
                    .HasConstraintName("FK_Notifications_Employees");
            });

            modelBuilder.Entity<Option>(entity =>
            {
                entity.HasKey(e => e.OptionId).HasName("PK__Options__92C7A1FF6287211A");

                entity.HasIndex(e => e.QuestionId, "IX_Options_QuestionId");

                entity.HasIndex(e => e.QuestionId, "UX_Options_Question_IsCorrect")
                    .IsUnique()
                    .HasFilter("([IsCorrect]=(1))");

                entity.Property(e => e.OptionId).HasDefaultValueSql("(newid())");
                entity.Property(e => e.OptionLabel)
                    .HasMaxLength(1)
                    .IsUnicode(false)
                    .IsFixedLength();

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.OptionCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__Options__Created__2334397B");

                entity.HasOne(d => d.Question)
    .WithMany(p => p.Option)
    .HasForeignKey(d => d.QuestionId)
    .HasConstraintName("FK__Options__Questio__22401542");


                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.OptionUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__Options__Updated__24285DB4");
            });

            modelBuilder.Entity<Practice>(entity =>
            {
                entity.HasKey(e => e.PracticeId).HasName("PK__Practice__352A17F2BC128909");

                entity.ToTable("Practice");

                entity.Property(e => e.PracticeId).HasDefaultValueSql("(newid())");
                entity.Property(e => e.Name).HasMaxLength(255);

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.PracticeCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__Practice__Create__05A3D694");

                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.PracticeUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__Practice__Update__0697FACD");
            });

            modelBuilder.Entity<QuestionAssignmentMapping>(entity =>
            {
                entity.HasKey(e => e.MappingId).HasName("PK__Question__8B57819D5A068CA4");

                entity.ToTable("QuestionAssignmentMapping");

                entity.HasIndex(e => e.AssignmentId, "IX_QuestionAssignmentMapping_AssignmentId");

                entity.HasIndex(e => e.QuestionId, "IX_QuestionAssignmentMapping_QuestionId");

                entity.HasIndex(e => new { e.AssignmentId, e.QuestionId }, "UQ_Assignment_Question").IsUnique();

                entity.Property(e => e.MappingId).HasDefaultValueSql("(newid())");

                entity.HasOne(d => d.Assignment).WithMany(p => p.QuestionAssignmentMappings)
                    .HasForeignKey(d => d.AssignmentId)
                    .HasConstraintName("FK__QuestionA__Assig__27F8EE98");

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.QuestionAssignmentMappingCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__QuestionA__Creat__29E1370A");

                entity.HasOne(d => d.Question).WithMany(p => p.QuestionAssignmentMappings)
                    .HasForeignKey(d => d.QuestionId)
                    .HasConstraintName("FK__QuestionA__Quest__28ED12D1");

                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.QuestionAssignmentMappingUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__QuestionA__Updat__2AD55B43");
            });

            modelBuilder.Entity<QuestionsMaster>(entity =>
            {
                entity.HasKey(e => e.QuestionId).HasName("PK__Question__0DC06FAC9551DFE7");

                entity.ToTable("QuestionsMaster");

                entity.Property(e => e.QuestionId).HasDefaultValueSql("(newid())");
                entity.Property(e => e.MaxScore).HasColumnType("decimal(18, 0)");
                entity.Property(e => e.QuestionType).HasMaxLength(50);

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.QuestionsMasterCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__Questions__Creat__1D7B6025");

                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.QuestionsMasterUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__Questions__Updat__1E6F845E");
            });

            modelBuilder.Entity<Response>(entity =>
            {
                entity.HasKey(e => e.ResponseId).HasName("PK__Response__1AAA646CD7468029");

                entity.Property(e => e.ResponseId).HasDefaultValueSql("(newid())");
                entity.Property(e => e.GitHubUrl)
                    .HasMaxLength(500)
                    .HasColumnName("GitHubURL");
                entity.Property(e => e.Score).HasColumnType("decimal(10, 2)");

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.ResponseCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__Responses__Creat__3552E9B6");

                entity.HasOne(d => d.Question).WithMany(p => p.Responses)
                    .HasForeignKey(d => d.QuestionId)
                    .HasConstraintName("FK__Responses__Quest__345EC57D");

                entity.HasOne(d => d.Submission).WithMany(p => p.Responses)
                    .HasForeignKey(d => d.SubmissionId)
                    .HasConstraintName("FK__Responses__Submi__336AA144");

                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.ResponseUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__Responses__Updat__36470DEF");
            });

            modelBuilder.Entity<ResponseReview>(entity =>
            {
                entity.HasKey(e => e.ResponseReviewId).HasName("PK__Response__803E3CF8E41AA857");

                entity.Property(e => e.ResponseReviewId).HasDefaultValueSql("(newid())");
                entity.Property(e => e.Score).HasColumnType("decimal(10, 2)");

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.ResponseReviewCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__ResponseR__Creat__3BFFE745");

                entity.HasOne(d => d.Response).WithMany(p => p.ResponseReviews)
                    .HasForeignKey(d => d.ResponseId)
                    .HasConstraintName("FK__ResponseR__Respo__3A179ED3");

                entity.HasOne(d => d.Reviewer).WithMany(p => p.ResponseReviewReviewers)
                    .HasForeignKey(d => d.ReviewerId)
                    .HasConstraintName("FK__ResponseR__Revie__3B0BC30C");

                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.ResponseReviewUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__ResponseR__Updat__3CF40B7E");
            });

            modelBuilder.Entity<Skill>(entity =>
            {
                entity.HasKey(e => e.SkillId).HasName("PK__Skills__DFA091873F6EB1C7");

                entity.Property(e => e.SkillId).HasDefaultValueSql("(newid())");
                entity.Property(e => e.AssignedSmeid).HasColumnName("AssignedSMEId");
                entity.Property(e => e.Name).HasMaxLength(255);

                entity.HasOne(d => d.AssignedSme).WithMany(p => p.SkillAssignedSmes)
                    .HasForeignKey(d => d.AssignedSmeid)
                    .HasConstraintName("FK_Skills_AssignedSME");

                entity.HasOne(d => d.CreatedByNavigation).WithMany(p => p.SkillCreatedByNavigations)
                    .HasForeignKey(d => d.CreatedBy)
                    .HasConstraintName("FK__Skills__CreatedB__0B5CAFEA");

                entity.HasOne(d => d.Practice).WithMany(p => p.Skills)
                    .HasForeignKey(d => d.PracticeId)
                    .HasConstraintName("FK__Skills__Practice__0A688BB1");

                entity.HasOne(d => d.UpdatedByNavigation).WithMany(p => p.SkillUpdatedByNavigations)
                    .HasForeignKey(d => d.UpdatedBy)
                    .HasConstraintName("FK__Skills__UpdatedB__0C50D423");
            });

            OnModelCreatingPartial(modelBuilder);
        }

        partial void OnModelCreatingPartial(ModelBuilder modelBuilder);
    }
}
