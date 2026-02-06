import React, { useEffect, useState, useMemo, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import { fetchReviewQueue } from "../../redux/slice/reviewSlice";
import { useAssignments } from "../../services/fetchAssignments";
import type { RootState, AppDispatch } from "../../redux/store";
import { SubmissionStatus } from "../../types/submission";
import {
  Box,
  Typography,
  Chip,
  CircularProgress,
  Select,
  MenuItem,
  TextField,
  Pagination,
  Stack,
} from "@mui/material";
import "./ReviewQueue.css";
import { getStatusText, isReviewedStatus } from "../../utils/submissionutils";

const ITEMS_PER_PAGE = 5;

function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = useState<T>(value);

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]);

  return debouncedValue;
}

const getStatusChipClass = (status: SubmissionStatus): string => {
  switch (status) {
    case SubmissionStatus.ReadyforReview:
      return "status-chip-ready";
    case SubmissionStatus.InReview:
      return "status-chip-in-review";
    case SubmissionStatus.Reviewed:
      return "status-chip-reviewed";
    default:
      return "status-chips";
  }
};

const ReviewQueue: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch<AppDispatch>();
  const reviewerId = useSelector((state: RootState) => state.auth.user?.employeeId);

  const [search, setSearch] = useState("");
  const [practice, setPractice] = useState("All Practices");
  const [skill, setSkill] = useState("All Skills");
  const [status, setStatus] = useState("All Status");
  const [page, setPage] = useState(1);

  const debouncedSearch = useDebounce(search, 500);

  const { queue, loading, error, totalPages } = useSelector(
    (state: RootState) => state.review
  );
  const { data: assignments = [], isLoading: assignmentsLoading } = useAssignments({});

  const filteredQueue = useMemo(() => {
    if (!queue || !reviewerId) return [];
    
    return queue.filter((item) => {
      return item.submittedBy !== reviewerId;
    });
  }, [queue, reviewerId]);

  const practices = useMemo(() => {
    const practiceMap = new Map();
    assignments.forEach((assignment) => {
      if (assignment.practicesId && assignment.practiceName) {
        practiceMap.set(assignment.practicesId, {
          practicesId: assignment.practicesId,
          practicesName: assignment.practiceName,
        });
      }
    });
    return Array.from(practiceMap.values());
  }, [assignments]);

  const skills = useMemo(() => {
    const skillMap = new Map();
    const filteredAssignments =
      practice === "All Practices"
        ? assignments
        : assignments.filter((a) => a.practicesId === practice);

    filteredAssignments.forEach((assignment) => {
      if (assignment.skillId && assignment.skillName) {
        skillMap.set(assignment.skillId, {
          skillId: assignment.skillId,
          skillName: assignment.skillName,
        });
      }
    });
    return Array.from(skillMap.values());
  }, [assignments, practice]);

  const fetchData = useCallback(() => {
    if (reviewerId && reviewerId !== "null" && reviewerId !== "undefined") {
      const params = {
        reviewerId,
        page,
        limit: ITEMS_PER_PAGE,
        search: debouncedSearch || undefined,
        practiceId: practice !== "All Practices" ? practice : undefined,
        skillId: skill !== "All Skills" ? skill : undefined,
        status: status !== "All Status" ? status : undefined,
      };
      dispatch(fetchReviewQueue(params));
    } else {
      console.warn("Reviewer ID missing — cannot load review queue.");
    }
  }, [dispatch, reviewerId, page, debouncedSearch, practice, skill, status]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    setSkill("All Skills");
    setPage(1);
  }, [practice]);

  useEffect(() => {
    setPage(1);
  }, [skill, status, debouncedSearch]);

  const handleClaim = (submissionId: string, itemStatus: SubmissionStatus) => {
    navigate(`/review/${submissionId}`, {
      state: { status: getStatusText(itemStatus) },
    });
  };

  const getAssignmentDetails = (item: any) => {
    const assignment = assignments.find((a) => a.title === item.assignmentTitle);
    return {
      skillName: assignment?.skillName || "Unknown Skill",
      assignmentType: assignment?.type || "Unknown Type",
    };
  };

  return (
    <Box className="page-wrapper">
      <Box className="content-wrapper">
        <Typography variant="h4" className="title">
          Review Queue
        </Typography>

        <Box className="filters-container">
          <Select
            value={practice}
            onChange={(e) => setPractice(e.target.value)}
            disabled={assignmentsLoading || loading}
            className="select-styles"
          >
            <MenuItem value="All Practices">All Practices</MenuItem>
            {practices.map((prac) => (
              <MenuItem key={prac.practicesId} value={prac.practicesId}>
                {prac.practicesName}
              </MenuItem>
            ))}
          </Select>

          <Select
            value={skill}
            onChange={(e) => setSkill(e.target.value)}
            disabled={assignmentsLoading || loading}
            className="select-styles"
          >
            <MenuItem value="All Skills">All Skills</MenuItem>
            {skills.map((sk) => (
              <MenuItem key={sk.skillId} value={sk.skillId}>
                {sk.skillName}
              </MenuItem>
            ))}
          </Select>

          <Select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            disabled={loading}
            className="select-styles"
          >
            <MenuItem value="All Status">All Status</MenuItem>
            <MenuItem value="Ready for Review">Ready for Review</MenuItem>
            <MenuItem value="In Review">In Review</MenuItem>
            <MenuItem value="Reviewed">Reviewed</MenuItem>
          </Select>

          <TextField
            placeholder="Search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            fullWidth
            variant="outlined"
            className="search-field"
          />
        </Box>

        {loading || assignmentsLoading ? (
          <CircularProgress className="loading-spinner" />
        ) : error ? (
          <Typography className="error-text">{error}</Typography>
        ) : filteredQueue.length === 0 ? (
          <Typography className="no-results-text">
            No submissions found matching your filters.
          </Typography>
        ) : (
          <>
            {filteredQueue.map((item) => {
              const { skillName, assignmentType } = getAssignmentDetails(item);
              const statusText = getStatusText(item.status);
              const isReviewed = isReviewedStatus(item.status);

              return (
                <Box key={item.submissionId} className="card-wrapper">
                  <Box className="skill-name-container">
                    <Typography variant="h5" className="skill-name-text">
                      {skillName}
                    </Typography>
                    <Chip
                      label={statusText}
                      className={getStatusChipClass(item.status)}
                    />
                  </Box>

                  <Typography variant="h6" className="assignment-title-text">
                    {item.assignmentTitle} | {assignmentType}
                  </Typography>

                  <Box className="card-bottom-container">
                    <Typography variant="body2" className="submitted-date">
                      {item.candidateName} - Submitted on{" "}
                      {new Date(item.submittedAt).toLocaleString("en-IN", {
                        day: "2-digit",
                        month: "short",
                        year: "numeric",
                        hour: "2-digit",
                        minute: "2-digit",
                        second: "2-digit",
                      })}
                    </Typography>

                    <Chip
                      label={isReviewed ? "View" : "Review"}
                      className="chip-button"
                      onClick={() => handleClaim(item.submissionId, item.status)}
                    />
                  </Box>
                </Box>
              );
            })}

            {totalPages > 1 && (
              <Stack className="pagination-container">
                <Pagination
                  count={totalPages}
                  page={page}
                  onChange={(_, value) => setPage(value)}
                  color="primary"
                  className="pagination-styles"
                />
              </Stack>
            )}
          </>
        )}
      </Box>
    </Box>
  );
};

export default ReviewQueue;