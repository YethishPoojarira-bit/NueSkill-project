import React, { useMemo, useState } from "react";
import {
  Box,
  Card,
  CircularProgress,
  MenuItem,
  Pagination,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import AssignmentCard from "../../components/AssignmentCard/AssignmentCard";
import { useAssignments } from "../../services/fetchAssignments";
import type { Assignment } from "../../types/assignment";
import "./Dashboard.css";

const Dashboard: React.FC = () => {
  const [search, setSearch] = useState("");
  const [selectedPractice, setSelectedPractice] = useState<string | "All">("All");
  const [selectedSkill, setSelectedSkill] = useState<string | "All">("All");
  const [page, setPage] = useState(1);
  const cardsPerPage = 9;

  const {
    data: allAssignments = [],
    isLoading,
    isError,
  } = useAssignments({}) as {
    data: Assignment[];
    isLoading: boolean;
    isError: boolean;
  };

  const practices = useMemo(() => {
    const unique = new Map<string, { practicesId: string; name: string }>();
    allAssignments.forEach((a) => {
      if (a.practicesId && !unique.has(a.practicesId)) {
        unique.set(a.practicesId, {
          practicesId: a.practicesId,
          name: a.practiceName,
        });
      }
    });
    return Array.from(unique.values());
  }, [allAssignments]);

  const skills = useMemo(() => {
    const unique = new Map<string, { skillId: string; name: string }>();
    allAssignments
      .filter(
        (a) => selectedPractice === "All" || a.practicesId === selectedPractice
      )
      .forEach((a) => {
        if (a.skillId && !unique.has(a.skillId)) {
          unique.set(a.skillId, { skillId: a.skillId, name: a.skillName });
        }
      });
    return Array.from(unique.values());
  }, [allAssignments, selectedPractice]);

  const filteredAssignments = useMemo(() => {
    let assignments = allAssignments;
    if (selectedPractice !== "All")
      assignments = assignments.filter((a) => a.practicesId === selectedPractice);
    if (selectedSkill !== "All")
      assignments = assignments.filter((a) => a.skillId === selectedSkill);
    if (search.trim()) {
      const term = search.toLowerCase();
      assignments = assignments.filter((a) =>
        a.title.toLowerCase().includes(term)
      );
    }
    return assignments;
  }, [allAssignments, selectedPractice, selectedSkill, search]);

  const totalPages = Math.ceil(filteredAssignments.length / cardsPerPage);
  const paginatedAssignments = filteredAssignments.slice(
    (page - 1) * cardsPerPage,
    page * cardsPerPage
  );

  return (
    <Box className="dashboard-root">
      <Typography variant="h5" className="dashboard-header-title">
        Find an Assignment
      </Typography>
      <Typography variant="body2" className="dashboard-header-subtitle">
        Explore assignments to assess and enhance your skills.
      </Typography>

      <Card className="dashboard-card">
        <Box className="search-input">
          <TextField
            fullWidth
            placeholder="Search assignments..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            variant="outlined"
          />
        </Box>

        <Box className="dropdown-container">
          <TextField
            select
            label="Practices"
            value={selectedPractice}
            onChange={(e) => {
              const value = e.target.value || "All";
              setSelectedPractice(value);
              setSelectedSkill("All");
              setPage(1);
            }}
            className="dropdown"
            fullWidth
            InputLabelProps={{ className: "input-label" }}
            SelectProps={{
              MenuProps: {
                PaperProps: {
                  className: "dropdown-menu-paper",
                },
              },
            }}
          >
            <MenuItem value="All">All Practices</MenuItem>
            {practices.map((p) => (
              <MenuItem key={p.practicesId} value={p.practicesId}>
                {p.name}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            select
            label="Skills"
            value={selectedSkill}
            onChange={(e) => {
              const value = e.target.value || "All";
              setSelectedSkill(value);
              setPage(1);
            }}
            className="dropdown"
            fullWidth
            InputLabelProps={{ className: "input-label" }}
            SelectProps={{
              MenuProps: {
                PaperProps: {
                  className: "dropdown-menu-paper",
                },
              },
            }}
          >
            <MenuItem value="All">All Skills</MenuItem>
            {skills.map((s) => (
              <MenuItem key={s.skillId} value={s.skillId}>
                {s.name}
              </MenuItem>
            ))}
          </TextField>
        </Box>
      </Card>

      {isLoading ? (
        <Box className="loading-box">
          <CircularProgress color="secondary" />
          <Typography className="loading-text">
            Loading assignments...
          </Typography>
        </Box>
      ) : isError ? (
        <Typography className="error-text">
          Failed to load assignments. Please try again later.
        </Typography>
      ) : paginatedAssignments.length === 0 ? (
        <Typography className="no-data-text">No assignments found.</Typography>
      ) : (
        <>
          <AssignmentCard assignments={paginatedAssignments} />
          {totalPages > 1 && (
            <Stack className="pagination">
              <Pagination
                count={totalPages}
                page={page}
                onChange={(_, value) => setPage(value)}
                color="secondary"
              />
            </Stack>
          )}
        </>
      )}
    </Box>
  );
};

export default Dashboard;