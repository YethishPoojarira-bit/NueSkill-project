import React, { useEffect, useState } from "react";
import {
  Box,
  Typography,
  Select,
  MenuItem,
  Button,
  CircularProgress,
  Paper,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  Pagination,
  Chip,
} from "@mui/material";
import axios from "axios";
import toast from "react-hot-toast";
import "./AdminDashboardStyles.css";

interface Submission {
  submissionId: string;
  consultantName: string;
  assignmentName: string;
  dateOfSubmission: string;
  isAssigned?: boolean;
}

interface Reviewer {
  reviewerId: string;
  name: string;
  email: string;
}

const AssignReviewer: React.FC = () => {
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [reviewers, setReviewers] = useState<Reviewer[]>([]);
  const [selectedReviewer, setSelectedReviewer] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [assigning, setAssigning] = useState<Record<string, boolean>>({});
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [selectedSubmission, setSelectedSubmission] = useState<string | null>(null);
  const [page, setPage] = useState(1);

  const itemsPerPage = 6;
  const baseUrl = import.meta.env.VITE_API_BASE_URL;

  const fetchData = async () => {
    try {
      setLoading(true);
      const [subRes, revRes] = await Promise.all([
        axios.get(`${baseUrl}/assignment/submissions?status=ReadyForReview`),
        axios.get(`${baseUrl}/reviewers`),
      ]);

      const submissionsData: Submission[] = (subRes.data || []).map((s: any) => ({
        submissionId: s.submissionId,
        consultantName: s.consultantName,
        assignmentName: s.assignmentName,
        dateOfSubmission: s.dateOfSubmission,
        isAssigned: s.status?.toLowerCase() === "assigned" || false,
      }));

      const sorted = [
        ...submissionsData.filter((s) => !s.isAssigned),
        ...submissionsData.filter((s) => s.isAssigned),
      ];

      setSubmissions(sorted);
      setReviewers(revRes.data || []);
    } catch (error) {
      console.error("Error fetching data:", error);
      toast.error("Failed to fetch data from backend.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [baseUrl]);

  const confirmAssign = (submissionId: string) => {
    setSelectedSubmission(submissionId);
    setConfirmOpen(true);
  };

  const handleAssign = async () => {
    if (!selectedSubmission) return;
    
    const reviewerId = selectedReviewer[selectedSubmission];
   
    if (!reviewerId) {
      toast.error("Please select a reviewer first.");
      return;
    }

    setAssigning((prev) => ({ ...prev, [selectedSubmission]: true }));

    try {
      const payload = {
        dto: {
          submissionId: selectedSubmission,
          reviewerId: reviewerId,
        },
      };

      await axios.post(`${baseUrl}/reviewers/assign`, payload);

      toast.success("Reviewer assigned successfully!");

      setSubmissions((prev) => {
        const updated = prev.map((s) =>
          s.submissionId === selectedSubmission ? { ...s, isAssigned: true } : s
        );
        const unassigned = updated.filter((s) => !s.isAssigned);
        const assigned = updated.filter((s) => s.isAssigned);
        return [...unassigned, ...assigned];
      });

      setTimeout(() => fetchData(), 800);
    } catch (error: any) {
      console.error("Assignment Error:", error);
      const backendMessage =
        error.response?.data?.errors?.dto?.[0] ||
        error.response?.data?.errors?.["$.submissionId"]?.[0] ||
        error.response?.data?.title ||
        "Failed to assign reviewer.";
      toast.error(backendMessage);
    } finally {
      setAssigning((prev) => {
        const copy = { ...prev };
        delete copy[selectedSubmission];
        return copy;
      });
      setConfirmOpen(false);
      setSelectedSubmission(null);
    }
  };

  const handlePageChange = (_: React.ChangeEvent<unknown>, value: number) => {
    setPage(value);
  };

  const startIndex = (page - 1) * itemsPerPage;
  const paginatedSubmissions = submissions.slice(startIndex, startIndex + itemsPerPage);

  if (loading) {
    return (
      <Box className="assign-loading">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box className="assign-container">
      <Typography variant="h5" fontWeight={700} className="assign-title">
        Assign Reviewer
      </Typography>
      <Typography className="assign-subtext">
        Manage and assign reviewers for submissions that are ready for review.
      </Typography>

      <Paper className="assign-paper">
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Consultant</TableCell>
              <TableCell>Assignment</TableCell>
              <TableCell>Date Submitted</TableCell>
              <TableCell>Reviewer</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Action</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {submissions.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} align="center" className="assign-empty">
                  No submissions ready for review.
                </TableCell>
              </TableRow>
            ) : (
              paginatedSubmissions.map((s) => (
                <TableRow key={s.submissionId}>
                  <TableCell>{s.consultantName}</TableCell>
                  <TableCell>{s.assignmentName}</TableCell>
                  <TableCell>
                    {new Date(s.dateOfSubmission).toLocaleDateString("en-IN", {
                      day: "2-digit",
                      month: "short",
                      year: "numeric",
                    })}
                  </TableCell>
                  <TableCell>
                    <Select
                      size="small"
                      value={selectedReviewer[s.submissionId] || ""}
                      onChange={(e) =>
                        setSelectedReviewer((prev) => ({
                          ...prev,
                          [s.submissionId]: e.target.value as string,
                        }))
                      }
                      disabled={s.isAssigned}
                      displayEmpty
                    >
                      <MenuItem value="" disabled>
                        Select Reviewer
                      </MenuItem>
                      {reviewers.map((r) => (
                        <MenuItem key={r.reviewerId} value={r.reviewerId}>
                          {r.name}
                        </MenuItem>
                      ))}
                    </Select>
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={s.isAssigned ? "Assigned" : "Pending"}
                      color={s.isAssigned ? "success" : "warning"}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>
                    <Button
                      variant="contained"
                      disabled={s.isAssigned || assigning[s.submissionId]}
                      onClick={() => confirmAssign(s.submissionId)}
                    >
                      {assigning[s.submissionId]
                        ? "Assigning..."
                        : s.isAssigned
                        ? "Assigned"
                        : "Assign"}
                    </Button>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </Paper>

      {submissions.length > itemsPerPage && (
        <Box className="assign-pagination">
          <Pagination
            count={Math.ceil(submissions.length / itemsPerPage)}
            page={page}
            onChange={handlePageChange}
            color="primary"
          />
        </Box>
      )}

      <Dialog open={confirmOpen} onClose={() => setConfirmOpen(false)}>
        <DialogTitle>Confirm Assignment</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Are you sure you want to assign this reviewer to the selected submission?
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfirmOpen(false)}>Cancel</Button>
          <Button onClick={handleAssign} variant="contained" color="primary">
            Confirm
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default AssignReviewer;
