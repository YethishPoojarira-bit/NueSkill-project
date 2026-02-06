import React from "react";
import type { Question } from "../../types/types";
import McqQuestion from "../MCQQuestion/MCQQuestion";
import FreeTextQuestion from "../FreeTextQuestion/FreeTextQuestion";
import GitHubLinkQuestion from "../GitHubQuestion/GitHubQuestion";
import "./QuestionRenderer.css";


type AnswerValue = string | { link: string; notes?: string };

interface Props {
  question: Question;
  value: AnswerValue;
  onAnswer: (answer: AnswerValue) => void;
}

const QuestionRenderer: React.FC<Props> = ({ question, value, onAnswer }) => {
  const type = question.type?.trim();

  switch (type) {
    case "MCQ":
      return (
        <McqQuestion
          options={question.options || []}
          value={typeof value === "string" ? value : ""}
          onAnswer={onAnswer}
        />
      );

    case "FreeText":
      return (
        <FreeTextQuestion
          value={typeof value === "string" ? value : ""}
          onAnswer={onAnswer}
        />
      );

    case "GitHub":
      return (
        <GitHubLinkQuestion
          value={typeof value === "object" ? value : { link: "", notes: "" }}
          onAnswer={onAnswer}
        />
      );

    default:
      return (
        <p className="unsupported-question">
          Unsupported question type: {question.type}
        </p>
      );
  }
};

export default QuestionRenderer;
