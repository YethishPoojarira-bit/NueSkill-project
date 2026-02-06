import React from "react";
import { RadioGroup, FormControlLabel, Radio } from "@mui/material";
import type { Option } from "../../types/types";
import "./McqQuestion.css";

interface Props {
  options: Option[];
  value: string;
  onAnswer: (answer: string) => void;
}

const McqQuestion: React.FC<Props> = ({ options = [], value, onAnswer }) => {
  return (
    <RadioGroup
      value={value}
      onChange={(e) => onAnswer(e.target.value)}
      className="mcq-group"
    >
      {options.map((opt) => (
        <FormControlLabel
          key={opt.optionId}
          value={opt.optionText}
          control={<Radio className="mcq-radio" />}
          label={opt.optionText}
          className={`mcq-option ${value === opt.optionText ? "selected" : ""}`}
        />
      ))}
    </RadioGroup>
  );
};

export default McqQuestion;
