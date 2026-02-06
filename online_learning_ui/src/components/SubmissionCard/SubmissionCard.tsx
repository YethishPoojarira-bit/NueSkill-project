import { useNavigate } from "react-router-dom";
import React from "react";
import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";
import Chip from "@mui/material/Chip";
import Button from "@mui/material/Button";
import "./submissionCard.css"; 
import { Submission } from "../../types/submission";
import { getStatusText, isReviewedStatus } from "../../utils/submissionutils";

const SubmissionCard: React.FC<{ submission: Submission }> = ({ submission }) => {
  const navigate = useNavigate();

  const handleViewReport = () => {
    navigate(`/submission/${submission.submissionId}`);
  };

  const isReviewed = isReviewedStatus(submission.status);
  const displayTitle = submission.title || "Untitled Submission";

  return (
    <Box className="submission-card">
      <Typography variant="h6" className="submission-title">
        {displayTitle}
      </Typography>

      {submission.submittedAt ? (
        <Typography variant="body2" className="submission-date">
          Submitted on {new Date(submission.submittedAt).toLocaleString()}
        </Typography>
      ) : (
        <Typography variant="body2" className="submission-date">
          Submission date not available
        </Typography>
      )}

      <Box className="submission-footer">
        <Chip
          label={getStatusText(submission.status)}
          className="submission-chip"
        />

        <Button
          variant="contained"
          size="small"
          onClick={handleViewReport}
          disabled={!isReviewed}
          className={`submission-view-btn ${
            isReviewed ? "active" : "disabled"
          }`}
        >
          View Report
        </Button>
      </Box>
    </Box>
  );
};

export default SubmissionCard;
