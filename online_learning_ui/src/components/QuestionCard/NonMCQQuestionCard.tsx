import { CardContent, Typography, Divider } from "@mui/material";
import { QuestionReview } from "../../types/types";
import "./QuestionCard.css";

interface Props {
  q: QuestionReview;
  index: number;
}

const NonMCQQuestionCard = ({ q, index }: Props) => {
  return (
    <div className="styled-card">
      <CardContent>
      
        <Typography className="question-title">
           Question {index + 1}
        </Typography>

    
        <div className="question-text">{q.questionText}</div>

        <Divider className="styled-divider" />

     
        <div className="ars-box answer-box scrollable-box">
          <span className="label-text">Your Answer:</span>
          <p className="content-text">{q.selectedAnswer || "No response provided."}</p>
        </div>

        <div className="ars-box feedback-box scrollable-box">
          <span className="label-text">Feedback:</span>
          <p className="content-text">{q.feedback || "No feedback provided."}</p>
        </div>

        <div className="score-chip-wrapper">
          <div className="score-chip">Score: {q.marksObtained}</div>
        </div>
      </CardContent>
    </div>
  );
};

export default NonMCQQuestionCard;
