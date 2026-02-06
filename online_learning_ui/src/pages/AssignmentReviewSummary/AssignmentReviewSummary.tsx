import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { useSelector } from "react-redux";
import { Typography, CircularProgress } from "@mui/material";
import { getSubmissionReview } from "../../services/submissionService";
import QuestionCard from "../../components/QuestionCard/QuestionCard";
import NonMCQQuestionCard from "../../components/QuestionCard/NonMCQQuestionCard";
import "./AssignmentReviewSummary.css";
import { AssignmentReview } from "../../types/types";
import type { RootState } from "../../redux/store";

const AssignmentReviewSummary = () => {
  const { submissionId } = useParams<{ submissionId?: string }>();
  const employeeId = useSelector(
    (state: RootState) => state.auth.user?.employeeId
  );

  const [data, setData] = useState<AssignmentReview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      if (!submissionId) {
        setError("Submission ID is missing.");
        setLoading(false);
        return;
      }

      if (!employeeId) {
        setError("Employee ID is missing.");
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        const res = await getSubmissionReview(submissionId, employeeId);
        if (!res) {
          setError("No submission review found.");
        } else {
          setData(res as AssignmentReview);
        }
      } catch (err: unknown) {
        if (err instanceof Error) {
          console.error(err.message);
        } else {
          console.error(err);
        }
        setError("Failed to load submission review.");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [submissionId, employeeId]);

  if (loading)
    return (
      <div className="ars-loading-wrapper">
        <CircularProgress />
      </div>
    );

  if (error) return <Typography className="ars-error-text">{error}</Typography>;
  if (!data)
    return <Typography className="ars-error-text">No data found.</Typography>;

  const totalMarks = data.questionReviews.reduce(
    (sum, q) => sum + (q.marksObtained || 0),
    0
  );

  const totalMaxMarks = data.questionReviews.reduce(
    (sum, q) => sum + (q.maxScore || 0),
    0
  );

  return (
    <div className="ars-container">
      <div className="ars-header-card">
        <Typography className="ars-header-title">
          {data.assignmentTitle}
        </Typography>

        <div className="ars-header-chips">
          <div className="ars-chip">
            Total Questions: {data.questionReviews.length}
          </div>
          <div className="ars-chip success">
            Total Marks: {totalMarks} / {totalMaxMarks}
          </div>
        </div>
      </div>

      {data.questionReviews.map((q, index) =>
        q.questionType === "MCQ" ? (
          <QuestionCard key={q.questionId} q={q} index={index} />
        ) : (
          <NonMCQQuestionCard key={q.questionId} q={q} index={index} />
        )
      )}
    </div>
  );
};

export default AssignmentReviewSummary;
