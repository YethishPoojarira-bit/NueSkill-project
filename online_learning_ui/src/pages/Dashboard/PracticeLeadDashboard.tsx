import React, { useEffect, useState } from "react";
import axios from "axios";
import {
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
  Alert,
  Button,
  Stack,
  TextField,
  MenuItem,
} from "@mui/material";
import {
  LocalizationProvider,
  DatePicker,
} from "@mui/x-date-pickers";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import dayjs, { Dayjs } from "dayjs";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import "./PracticeLeadDashboard.css";

interface StatusCountDto {
  status: string;
  count: number;
}

interface DashboardData {
  totalAssignments: number;
  reviewedPercentage: number;
  totalSkills: number;
  statusData: StatusCountDto[];
}

interface Skill {
  skillId: string;
  name: string;
}

interface Practice {
  practiceId: string;
  name: string;
}

const PracticeLeadDashboard: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [skills, setSkills] = useState<Skill[]>([]);
  const [practices, setPractices] = useState<Practice[]>([]);
  const [selectedPractice, setSelectedPractice] = useState<string>("All");
  const [selectedSkill, setSelectedSkill] = useState<string>("All");
  const [selectedTimeRange, setSelectedTimeRange] = useState<string>("30");
  const [customStartDate, setCustomStartDate] = useState<Dayjs | null>(null);
  const [customEndDate, setCustomEndDate] = useState<Dayjs | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");

  const baseUrl =
    import.meta.env.VITE_API_BASE_URL
  const token = sessionStorage.getItem("token")


  const fetchPractices = async () => {
    try {
      const res = await axios.get<Practice[]>(`${baseUrl}/practices`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setPractices(res.data);
    } catch (err) {
      console.error(err);
    }
  };


  const fetchSkills = async (practiceId?: string) => {
    try {
      let url = `${baseUrl}/skills`;
      if (practiceId && practiceId !== "All") url += `?practiceId=${practiceId}`;
      const res = await axios.get<Skill[]>(url, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setSkills(res.data);
    } catch (err) {
      console.error(err);
    }
  };


  const fetchDashboardData = async (
    practiceId?: string,
    skillId?: string,
    timeRange?: string,
    startDate?: Dayjs | null,
    endDate?: Dayjs | null
  ) => {
    try {
      setLoading(true);
      setError("");
      let url = `${baseUrl}/review/dashboard`;
      const params: string[] = [];

      if (practiceId && practiceId !== "All") params.push(`practiceId=${practiceId}`);
      if (skillId && skillId !== "All") params.push(`skillId=${skillId}`);


      if (startDate && endDate) {
        params.push(`startDate=${startDate.format("YYYY-MM-DD")}`);
        params.push(`endDate=${endDate.format("YYYY-MM-DD")}`);
      } else if (timeRange && timeRange !== "all" && timeRange !== "custom") {
        params.push(`days=${timeRange}`);
      }

      if (params.length > 0) url += `?${params.join("&")}`;
      const res = await axios.get<DashboardData>(url, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setData(res.data);
    } catch (err: any) {
      console.error("Dashboard fetch failed:", err);
      setError(
        err.response?.status === 401
          ? "Unauthorized: Please log in again."
          : "Failed to load dashboard data."
      );
    } finally {
      setLoading(false);
    }
  };


  useEffect(() => {
    fetchPractices();
    fetchSkills();
    fetchDashboardData("All", "All", "30");
  }, []);


  const handlePracticeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const practiceId = e.target.value;
    setSelectedPractice(practiceId);
    fetchSkills(practiceId);
    setSelectedSkill("All");
    fetchDashboardData(practiceId, "All", selectedTimeRange, customStartDate, customEndDate);
  };

  const handleSkillChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const skillId = e.target.value;
    setSelectedSkill(skillId);
    fetchDashboardData(selectedPractice, skillId, selectedTimeRange, customStartDate, customEndDate);
  };

  const handleTimeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const timeRange = e.target.value;
    setSelectedTimeRange(timeRange);
    setCustomStartDate(null);
    setCustomEndDate(null);

    if (timeRange !== "custom") {
      fetchDashboardData(selectedPractice, selectedSkill, timeRange);
    }
  };

  const handleCustomDateFetch = () => {
    if (!customStartDate || !customEndDate) {
      alert("Please select both start and end dates.");
      return;
    }

    fetchDashboardData(
      selectedPractice,
      selectedSkill,
      undefined,
      customStartDate,
      customEndDate
    );
  };


  const handleExportFromUI = () => {
    if (!data) {
      alert("No data available to export.");
      return;
    }
    let csv = "Metric,Value\n";
    csv += `Total Assignments,${data.totalAssignments}\n`;
    csv += `Reviewed Percentage,${data.reviewedPercentage.toFixed(1)}%\n`;
    csv += `Total Skills,${data.totalSkills}\n\n`;
    csv += "Assignment Status,Count\n";
    data.statusData.forEach((item) => {
      csv += `${item.status},${item.count}\n`;
    });
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const link = document.createElement("a");
    const url = URL.createObjectURL(blob);
    link.href = url;
    link.setAttribute("download", "performance_overview_data.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };


  if (loading)
    return (
      <Box className="dashboard-loading">
        <CircularProgress color="primary" />
        <Typography variant="h6">Loading Performance Overview...</Typography>
      </Box>
    );


  if (error)
    return (
      <Box className="dashboard-error-container">
        <Alert severity="error" className="dashboard-error-alert">
          {error}
        </Alert>
      </Box>
    );


  if (!data)
    return (
      <Typography className="no-data-text">
        No dashboard data available.
      </Typography>
    );

  return (
    <Box className="practice-lead-container">
      <Box className="dashboard-header">
        <Typography variant="h4" className="practice-lead-title">
          Performance Overview
        </Typography>


        <Box className="filter-container">
          <TextField
            select
            label="Practice"
            value={selectedPractice}
            onChange={handlePracticeChange}
            className="filter-dropdown"
          >
            <MenuItem value="All">All Practices</MenuItem>
            {practices.map((p) => (
              <MenuItem key={p.practiceId} value={p.practiceId}>
                {p.name}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            select
            label="Skill"
            value={selectedSkill}
            onChange={handleSkillChange}
            className="filter-dropdown"
          >
            <MenuItem value="All">All Skills</MenuItem>
            {skills.map((s) => (
              <MenuItem key={s.skillId} value={s.skillId}>
                {s.name}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            select
            label="Time Range"
            value={selectedTimeRange}
            onChange={handleTimeChange}
            className="filter-dropdown"
          >
            <MenuItem value="1">Last Day</MenuItem>
            <MenuItem value="7">Last 7 Days</MenuItem>
            <MenuItem value="30">Last 30 Days</MenuItem>
            <MenuItem value="90">Last 90 Days</MenuItem>
            <MenuItem value="custom">Custom Range</MenuItem>
          </TextField>


          {selectedTimeRange === "custom" && (
            <LocalizationProvider dateAdapter={AdapterDayjs}>
              <Stack direction="row" spacing={2} alignItems="center">
                <DatePicker
                  label="Start Date"
                  value={customStartDate}
                  onChange={(newDate: Dayjs | null) => setCustomStartDate(newDate)}
                />
                <DatePicker
                  label="End Date"
                  value={customEndDate}
                  onChange={(newDate: Dayjs | null) => setCustomEndDate(newDate)}
                />
                <Button
                  variant="contained"
                  onClick={handleCustomDateFetch}
                  disabled={!customStartDate || !customEndDate}
                >
                  Apply
                </Button>
              </Stack>
            </LocalizationProvider>
          )}
        </Box>
      </Box>


      <Box className="kpi-container">
        <Card className="kpi-card">
          <CardContent>
            <Typography className="kpi-label">Total Assignments</Typography>
            <Typography className="kpi-value">{data.totalAssignments}</Typography>
          </CardContent>
        </Card>
        <Card className="kpi-card">
          <CardContent>
            <Typography className="kpi-label">Reviewed (%)</Typography>
            <Typography className="kpi-value">
              {data.reviewedPercentage.toFixed(1)}%
            </Typography>
          </CardContent>
        </Card>
        <Card className="kpi-card">
          <CardContent>
            <Typography className="kpi-label">Total Skills</Typography>
            <Typography className="kpi-value">{data.totalSkills}</Typography>
          </CardContent>
        </Card>
      </Box>


      <Card className="chart-card">
        <CardContent>
          <Typography variant="h6" className="chart-title">
            Assignments by Status
          </Typography>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data.statusData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="status" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#1976d2" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>


      <Stack direction="row" spacing={2} className="fixed-export-button">
        <Button variant="contained" onClick={handleExportFromUI}>
          Export CSV
        </Button>
      </Stack>
    </Box>
  );
};

export default PracticeLeadDashboard;
