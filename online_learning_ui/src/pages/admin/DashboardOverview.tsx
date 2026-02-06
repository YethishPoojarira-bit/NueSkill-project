import React, { useEffect, useState } from "react";
import {
  Box,
  Card,
  CardContent,
  Typography,
  CircularProgress,
} from "@mui/material";
import axios from "axios";
import "./AdminDashboardStyles.css";

interface DashboardStats {
  totalSubmissions: number;
  readyForReview: number;
  inReview: number;
  completed: number;
}

const DashboardOverview: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const baseUrl = import.meta.env.VITE_API_BASE_URL;

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await axios.get(`${baseUrl}/reviewers/overview`);
        setStats(res.data);
      } catch {
        console.error("Failed to fetch dashboard stats");
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, [baseUrl]);

  if (loading)
    return (
      <Box className="dashboard-loading">
        <CircularProgress />
      </Box>
    );

  return (
    <Box className="dashboard-overview-container">
      <Typography variant="h5" fontWeight={700} className="dashboard-title">
        Dashboard Overview
      </Typography>

      <Box className="dashboard-card-grid">
        {stats ? (
          <>
            <Card className="dashboard-card">
              <CardContent>
                <Typography variant="h6" className="dashboard-card-label">
                  Total Submissions
                </Typography>
                <Typography variant="h4" className="dashboard-card-value">
                  {stats.totalSubmissions}
                </Typography>
              </CardContent>
            </Card>

            <Card className="dashboard-card">
              <CardContent>
                <Typography variant="h6" className="dashboard-card-label">
                  Ready for Review
                </Typography>
                <Typography variant="h4" className="dashboard-card-value">
                  {stats.readyForReview}
                </Typography>
              </CardContent>
            </Card>

            <Card className="dashboard-card">
              <CardContent>
                <Typography variant="h6" className="dashboard-card-label">
                  In Review
                </Typography>
                <Typography variant="h4" className="dashboard-card-value">
                  {stats.inReview}
                </Typography>
              </CardContent>
            </Card>
          </>
        ) : (
          <Typography>No data available</Typography>
        )}
      </Box>
    </Box>
  );
};

export default DashboardOverview;
