import React, { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";
import CircularProgress from "@mui/material/CircularProgress";
import Pagination from "@mui/material/Pagination";
import { fetchSubmissions } from "../../services/submissionService";
import SubmissionCard from "../../components/SubmissionCard/SubmissionCard";
import { setSubmissions } from "../../redux/slice/submissionsSlice";
import type { RootState } from "../../redux/store";
import type { Submission } from "../../types/types";
import "./submissions.css";

const ITEMS_PER_PAGE = 9;

const SubmissionsPage: React.FC = () => {
  const dispatch = useDispatch();
  const { submissions } = useSelector((state: RootState) => state.submissions);
  const { user } = useSelector((state: RootState) => state.auth);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentPage, setCurrentPage] = useState(1);

  const totalPages = Math.ceil(submissions.length / ITEMS_PER_PAGE);

  useEffect(() => {
    const loadSubmissions = async () => {
      const employeeId = user?.employeeId;
      if (!employeeId) {
        setError("Employee ID not found. Please log in again.");
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        const data = await fetchSubmissions(employeeId);

        const formattedSubmissions: Submission[] = data.map((s: Submission) => ({
          submissionId: s.submissionId,
          title: s.title,
          type: s.type,
          submittedAt: s.submittedAt,
          status: s.status,
          employeeId: s.employeeId,
        }));

        dispatch(setSubmissions(formattedSubmissions));
      } catch {
        setError("Failed to load submissions. Please try again later.");
      } finally {
        setLoading(false);
      }
    };

    loadSubmissions();
  }, [user, dispatch]);

  const handlePageChange = (_event: React.ChangeEvent<unknown>, page: number) => {
    setCurrentPage(page);
  };

  const paginatedSubmissions = submissions.slice(
    (currentPage - 1) * ITEMS_PER_PAGE,
    currentPage * ITEMS_PER_PAGE
  );

  return (
    <Box className="submissions-page-wrapper">
      <Box className="submissions-content-wrapper">
        <Typography variant="h4" className="submissions-title">
          My Submissions
        </Typography>

        {loading ? (
          <Box className="submissions-loading-container">
            <CircularProgress className="submissions-spinner" />
          </Box>
        ) : error ? (
          <Typography className="submissions-error-text">{error}</Typography>
        ) : !submissions.length ? (
          <Typography className="submissions-empty-text">
            No submissions found.
          </Typography>
        ) : (
          <>
            {paginatedSubmissions.map((submission) => (
              <Box
                key={submission.submissionId}
                className="submissions-card-wrapper"
              >
                <SubmissionCard submission={submission} />
              </Box>
            ))}

            {totalPages > 1 && (
              <Box className="submissions-pagination-wrapper">
                <Pagination
                  count={totalPages}
                  page={currentPage}
                  onChange={handlePageChange}
                  className="submissions-pagination"
                />
              </Box>
            )}
          </>
        )}
      </Box>
    </Box>
  );
};

export default SubmissionsPage;
