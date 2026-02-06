import React from "react";
import { TextField, Box, Typography } from "@mui/material";
import "./GitHubQuestion.css";

interface Props {
  value: {
    link: string;
    notes?: string;
  };
  onAnswer: (answer: { link: string; notes?: string }) => void;
}

const GitHubLinkQuestion: React.FC<Props> = ({ value, onAnswer }) => {
  return (
    <Box className="github-container">
      <Typography className="github-label">GitHub Link</Typography>
      <TextField
        fullWidth
        type="url"
        value={value?.link || ""}
        onChange={(e) => onAnswer({ ...value, link: e.target.value })}
        className="github-input"
        placeholder="Enter GitHub repository URL"
      />

      <Typography className="github-label">Notes (Optional)</Typography>
      <TextField
        multiline
        fullWidth
        rows={4}
        value={value?.notes || ""}
        onChange={(e) => onAnswer({ ...value, notes: e.target.value })}
        className="github-notes"
        placeholder="Add additional notes here..."
      />
    </Box>
  );
};

export default GitHubLinkQuestion;
