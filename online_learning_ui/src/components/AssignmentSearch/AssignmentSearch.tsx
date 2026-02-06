import React from "react";
import {Box, TextField, MenuItem, Select, InputLabel, FormControl, } from "@mui/material";

interface AssignmentSearchProps {
  search: string;
  setSearch: (val: string) => void;
  practices: { practicesId: number; name: string }[];
  selectedPractice: number | "";
  setSelectedPractice: (id: number | "") => void;
  skills: { skillId: number; name: string }[];
  selectedSkill: number | "";
  setSelectedSkill: (id: number | "") => void;
}

const AssignmentSearch: React.FC<AssignmentSearchProps> = ({
  search,
  setSearch,
  practices,
  selectedPractice,
  setSelectedPractice,
  skills,
  selectedSkill,
  setSelectedSkill,
}) => {
  return (
    <Box display="flex" gap={2} alignItems="center" mb={3}>
      <TextField
        placeholder="Search assignments..."
        variant="outlined"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        fullWidth
      />

      <FormControl sx={{ minWidth: 180 }}>
        <InputLabel>Practices</InputLabel>
        <Select
          value={selectedPractice}
          onChange={(e) =>
            setSelectedPractice(e.target.value ? Number(e.target.value) : "")
          }
          label="Practices"
        >
          <MenuItem value="">All Practices</MenuItem>
          {practices.map((p) => (
            <MenuItem key={p.practicesId} value={p.practicesId}>
              {p.name}
            </MenuItem>
          ))}
        </Select>
      </FormControl>

      <FormControl sx={{ minWidth: 180 }}>
        <InputLabel>Skills</InputLabel>
        <Select
          value={selectedSkill}
          onChange={(e) =>
            setSelectedSkill(e.target.value ? Number(e.target.value) : "")
          }
          label="Skills"
        >
          <MenuItem value="">All Skills</MenuItem>
          {skills.map((s) => (
            <MenuItem key={s.skillId} value={s.skillId}>
              {s.name}
            </MenuItem>
          ))}
        </Select>
      </FormControl>
    </Box>
  );
};

export default AssignmentSearch;


