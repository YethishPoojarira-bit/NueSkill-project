import React from "react";
import { TextField } from "@mui/material";
import "./FreeTextQuestion.css";

interface Props {
  value: string;
  onAnswer: (answer: string) => void;
}

const FreeTextQuestion: React.FC<Props> = ({ value, onAnswer }) => {
  return (
    <TextField
      multiline
      fullWidth
      rows={10}
      value={value}
      onChange={(e) => onAnswer(e.target.value)}
      className="free-text-field"
      placeholder="Type your answer here..."
    />
  );
};

export default FreeTextQuestion;
