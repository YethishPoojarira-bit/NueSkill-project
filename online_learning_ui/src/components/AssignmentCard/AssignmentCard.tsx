import React from "react";
import { useNavigate } from "react-router-dom";
import {
  Card,
  CardContent,
  Typography,
  Box,
  Button,
  Chip,
  Tooltip,
} from "@mui/material";
import { type Assignment } from "../../types/assignment";
import "./AssignmentCard.css";

interface Props {
  assignments: Assignment[];
}

const AssignmentCard: React.FC<Props> = ({ assignments }) => {
  const navigate = useNavigate();

  if (!assignments || assignments.length === 0) {
    return (
      <Box className="no-assignments">
        No assignments available at the moment.
      </Box>
    );
  }

  return (
    <Box className="grid-container">
      {assignments.map((assignment) => {
        const {
          assignmentId,
          title,
          description,
          skillName,
          timeLimitMinutes,
          practiceName,
        } = assignment;

        return (
          <Card key={assignmentId} className="assignment-card" tabIndex={0}>
            <CardContent className="assignment-card-content">
            
              <Box className="assignment-chips">
                {skillName && (
                  <Chip
                    label={`Skill: ${skillName}`}
                    size="small"
                    className="assignment-chip"
                  />
                )}
                {timeLimitMinutes && (
                  <Chip
                    label={`Time: ${timeLimitMinutes} min`}
                    size="small"
                    className="assignment-chip"
                  />
                )}
                {practiceName && (
                  <Chip
                    label={`Practice: ${practiceName}`}
                    size="small"
                    className="assignment-chip"
                  />
                )}
              </Box>

       
              <Typography
                variant="h6"
                className="assignment-title"
                gutterBottom
              >
                {title || "Untitled Assignment"}
              </Typography>

           
              <Tooltip title={description || ""} arrow placement="top-start">
                <Typography variant="body2" className="assignment-desc">
                  {description || "No description available."}
                </Typography>
              </Tooltip>
            </CardContent>

            <Tooltip title={`Start ${title || "assignment"}`} arrow>
              <Button
                variant="contained"
                aria-label={`Start ${title || "assignment"}`}
                className="start-button"
                onClick={() => navigate(`/assignment/${assignmentId}`)}
              >
                Start Assignment
              </Button>
            </Tooltip>
          </Card>
        );
      })}
    </Box>
  );
};

export default AssignmentCard;
