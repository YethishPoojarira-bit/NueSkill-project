import React, { useEffect, useState, useCallback } from "react";
import {
    Box,
    Card,
    CardContent,
    Typography,
    CircularProgress,
    Select,
    MenuItem,
    Button,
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

interface DashboardStats {
    totalSubmissions: number;
    readyForReview: number;
    inReview: number;
}

interface Submission {
    submissionId: string;
    consultantName: string;
    assignmentTitle: string;
    type: string;
    dateSubmitted: string;
    reviewerId?: string;
    reviewer: string;
    status: string;
    isAssigned?: boolean;
}

interface Reviewer {
    reviewerId: string;
    name: string;
    email: string;
}

const AdminDashboard: React.FC = () => {
    const [stats, setStats] = useState<DashboardStats | null>(null);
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

    const fetchDashboardStats = useCallback(async () => {
        try {
            const res = await axios.get(`${baseUrl}/reviewers/dashboard-stats`);
            setStats(res.data);
        } catch (error) {
            console.error("Failed to fetch dashboard stats:", error);
        }
    }, [baseUrl]);

    const fetchOverviewData = useCallback(async () => {
        try {
            setLoading(true);
            const [overviewRes, reviewersRes] = await Promise.all([
                axios.get(`${baseUrl}/reviewers/overview`),
                axios.get(`${baseUrl}/reviewers`),
            ]);

            const reviewerList: Reviewer[] = reviewersRes.data || [];
            setReviewers(reviewerList);

            const overview: any[] = overviewRes.data || [];
            const selectedMap: Record<string, string> = {};

            const mapped: Submission[] = overview.map((s, index) => {
                const submissionId = s.submissionId?.toString() || `temp-${index}`;
                const backendStatus = s.status?.toLowerCase() || "pending";
                const isAssigned =
                    backendStatus === "assigned" || !!(s.reviewerId || (s.reviewer && s.reviewer !== "Unassigned"));

                let assignedReviewerId = s.reviewerId || "";
                if (!assignedReviewerId && s.reviewer && s.reviewer !== "Unassigned") {
                    const match = reviewerList.find(
                        (r) => r.name.trim().toLowerCase() === s.reviewer.trim().toLowerCase()
                    );
                    assignedReviewerId = match?.reviewerId || "";
                }

                if (submissionId && assignedReviewerId) {
                    selectedMap[submissionId] = assignedReviewerId;
                }

                return {
                    submissionId,
                    consultantName: s.consultantName || "Unknown",
                    assignmentTitle: s.assignmentTitle || s.title || "Untitled",
                    type: s.type || "N/A",
                    dateSubmitted: s.dateSubmitted || s.submittedAt || "",
                    reviewerId: assignedReviewerId || undefined,
                    reviewer: s.reviewer || "Unassigned",
                    status: isAssigned ? "Assigned" : "Pending",
                    isAssigned,
                };
            });

            const notAssigned = mapped.filter((m) => !m.isAssigned);
            const assigned = mapped.filter((m) => m.isAssigned);

            setSelectedReviewer(selectedMap);
            setSubmissions([...notAssigned, ...assigned]);
        } catch (error) {
            console.error("Error fetching overview data:", error);
            toast.error("Failed to fetch dashboard data.");
        } finally {
            setLoading(false);
        }
    }, [baseUrl]);

    useEffect(() => {
        (async () => {
            await Promise.all([fetchDashboardStats(), fetchOverviewData()]);
        })();
    }, [fetchDashboardStats, fetchOverviewData]);

    const confirmAssign = (submissionId: string) => {
        setSelectedSubmission(submissionId);
        setConfirmOpen(true);
    };

    const handleAssign = async () => {
        if (!selectedSubmission) return;

        const reviewerId =
            selectedReviewer[selectedSubmission] ||
            submissions.find((s) => s.submissionId === selectedSubmission)?.reviewerId;


        

        if (!reviewerId) {
            toast.error("Please select a reviewer first.");
            return;
        }


        setAssigning((prev) => ({ ...prev, [selectedSubmission]: true }));

        try {
            const payload = {
                submissionId: selectedSubmission,
                reviewerId: reviewerId,
            };

            

            await axios.post(`${baseUrl}/reviewers/assign`, payload);


            toast.success("Reviewer assigned successfully!");

            setSubmissions((prev) => {
                const updated = prev.map((s) =>
                    s.submissionId === selectedSubmission
                        ? { ...s, status: "Assigned", isAssigned: true }
                        : s
                );
                const unassigned = updated.filter((s) => !s.isAssigned);
                const assigned = updated.filter((s) => s.isAssigned);
                return [...unassigned, ...assigned];
            });

            setTimeout(() => {
                fetchDashboardStats();
                fetchOverviewData();
            }, 800);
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

    const handlePageChange = (_: React.ChangeEvent<unknown>, value: number) => setPage(value);
    const startIndex = (page - 1) * itemsPerPage;
    const paginatedSubmissions = submissions.slice(startIndex, startIndex + itemsPerPage);

    if (loading) {
        return (
            <Box className="dashboard-loading">
                <CircularProgress />
            </Box>
        );
    }

    return (
        <Box className="dashboard-container">

            <Box className="dashboard-content">
                <Typography variant="h5" fontWeight={700} mb={4}>
                    Dashboard Overview
                </Typography>

                {stats && (
                    <Box className="dashboard-grid">
                        {[
                            { label: "Total Submissions", value: stats.totalSubmissions },
                            { label: "Ready for Review", value: stats.readyForReview },
                            { label: "In Review", value: stats.inReview },
                        ].map(({ label, value }) => (
                            <Card key={label} className="dashboard-card">
                                <CardContent>
                                    <Typography variant="h6">{label}</Typography>
                                    <Typography variant="h4" fontWeight={700}>
                                        {value}
                                    </Typography>
                                </CardContent>
                            </Card>
                        ))}
                    </Box>
                )}

                <Typography variant="h6" fontWeight={600} mb={2}>
                    Assign Reviewer
                </Typography>
                <Typography className="dashboard-subtext">
                    Manage and assign reviewers for submissions ready for review.
                </Typography>

                <Paper className="dashboard-table">
                    <Table>
                        <TableHead>
                            <TableRow>
                                <TableCell>Consultant</TableCell>
                                <TableCell>Assignment</TableCell>
                                <TableCell>Type</TableCell>
                                <TableCell>Date Submitted (IST)</TableCell>
                                <TableCell>Reviewer</TableCell>
                                <TableCell>Status</TableCell>
                                <TableCell>Action</TableCell>
                            </TableRow>
                        </TableHead>
                        <TableBody>
                            {paginatedSubmissions.length === 0 ? (
                                <TableRow>
                                    <TableCell colSpan={7} align="center">
                                        No submissions ready for review.
                                    </TableCell>
                                </TableRow>
                            ) : (
                                paginatedSubmissions.map((s) => (
                                    <TableRow key={s.submissionId}>
                                        <TableCell>{s.consultantName}</TableCell>
                                        <TableCell>{s.assignmentTitle}</TableCell>
                                        <TableCell>{s.type}</TableCell>
                                        <TableCell>{new Date(s.dateSubmitted).toLocaleString("en-IN")}</TableCell>
                                        <TableCell>
                                            <Select
                                                size="small"
                                                className="reviewer-select"
                                                value={selectedReviewer[s.submissionId] || s.reviewerId || ""}
                                                onChange={(e) =>
                                                    setSelectedReviewer((prev) => ({
                                                        ...prev,
                                                        [s.submissionId]: e.target.value as string,
                                                    }))
                                                }
                                                disabled={!!s.isAssigned}
                                                displayEmpty
                                                MenuProps={{
                                                    classes: { paper: 'admin-menu-paper' }
                                                }}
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
                                                className="admin-chip"
                                                label={s.status}
                                                color={s.status === "Assigned" ? "success" : "warning"}
                                                size="small"
                                            />
                                        </TableCell>
                                        <TableCell>
                                            <Button
                                                variant="contained"
                                                className={s.isAssigned ? "assigned-btn" : "assign-btn"}
                                                disabled={!!s.isAssigned || assigning[s.submissionId]}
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
                    <Box className="pagination-container admin-pagination">
                        <Pagination
                            count={Math.ceil(submissions.length / itemsPerPage)}
                            page={page}
                            onChange={handlePageChange}
                            color="primary"
                        />
                    </Box>
                )}

                <Dialog
                    open={confirmOpen}
                    onClose={() => setConfirmOpen(false)}
                    PaperProps={{
                        className: 'admin-dialog'
                    }}
                >
                    <DialogTitle>Confirm Assignment</DialogTitle>
                    <DialogContent>
                        <DialogContentText>
                            Are you sure you want to assign this reviewer to the selected submission?
                        </DialogContentText>
                    </DialogContent>
                    <DialogActions>
                        <Button onClick={() => setConfirmOpen(false)} className="cancel-btn">
                            Cancel
                        </Button>
                        <Button onClick={handleAssign} variant="contained" className="confirm-btn">
                            Confirm
                        </Button>
                    </DialogActions>
                </Dialog>
            </Box>
        </Box>
    );
};

export default AdminDashboard;


