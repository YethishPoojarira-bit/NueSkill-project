import { CardContent } from "@mui/material";
import { QuestionReview, QuestionType } from "../../types/types";
import "./QuestionCard.css";

interface Props {
  q: QuestionReview;
  index: number;
}

const QuestionCard = ({ q, index }: Props) => {
  return (
    <div className="styled-card">
      <CardContent>
        <div className="question-title">
          Question {index + 1}
        </div>
        <div className="question-text">{q.questionText}</div>
        {q.questionType === QuestionType.MCQ && (
          <div className="options-container">
            {q.options.map((opt) => {
              const isCorrect = opt.optionId === q.correctOptionId;
              const isWrongSelected = opt.isSelected && !isCorrect;
              const isSelected = opt.isSelected;

              let optionClass = "option-button";
              if (isCorrect) optionClass += " option-correct";
              if (isWrongSelected) optionClass += " option-wrong-selected";
              if (isSelected) optionClass += " option-selected";

              return (
                <button
                  key={opt.optionId}
                  className={optionClass}
                  disabled
                >
                  {opt.optionText}
                </button>
              );
            })}
          </div>
        )}

        {q.questionType !== QuestionType.MCQ && (
          <>
            <div className="answer-box">
              <strong>Your Answer:</strong> {q.selectedAnswer || "N/A"}
            </div>
            <div className="feedback-box" style={{ marginTop: "8px" }}>
              <strong>Feedback:</strong> {q.feedback || "No feedback provided"}
            </div>
          </>
        )}

        <div className="score-chip-wrapper">
          <div className="score-chip">Score: {q.marksObtained}</div>
        </div>
      </CardContent>
    </div>
  );
};

export default QuestionCard;