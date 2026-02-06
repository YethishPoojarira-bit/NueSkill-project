import React from "react";
import Paper from "@mui/material/Paper";
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import type { QuestionReview } from "../../types/types";

interface Props {
  question: QuestionReview;
  index: number;
}

const QuestionReviewCard: React.FC<Props> = ({ question, index }) => {
  return (
    <Paper sx={{ padding: 2, mb: 2, border: "1px solid #ccc" }}>
      <Typography variant="subtitle1" fontWeight="bold">
        Q{index + 1}: {question.questionText}
      </Typography>

      {question.questionText === "MCQ" ? (
        <Box mt={1}>
          {question.options.map((opt) => (
            <Typography
              key={opt.optionId}
              sx={{
                color: opt.isCorrect ? "green" : opt.isSelected ? "orange" : "inherit",
                fontWeight: opt.isCorrect || opt.isSelected ? "bold" : "normal",
              }}
            >
              {opt.optionText}
              {opt.isCorrect && " (Correct)"}
              {opt.isSelected && " (Your Answer)"}
            </Typography>
          ))}
        </Box>
      ) : (
        <Box mt={1}>
          <Typography>Your Answer: {question.selectedAnswer}</Typography>
        </Box>
      )}

      <Typography mt={1}>Marks Obtained: {question.marksObtained}</Typography>
      {question.feedback && <Typography>Feedback: {question.feedback}</Typography>}
    </Paper>
  );
};

export default QuestionReviewCard;
