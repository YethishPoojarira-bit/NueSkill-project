import { Routes, Route, Navigate } from "react-router-dom";
import { useSelector } from "react-redux";
import { RootState } from "../redux/store";

import ProtectedRoute from "../routes/ProtectedRoutes/ProtectedRoute";
import AuthenticatedRoute from "./AuthenticatedRoute";
import RequireRole, { ROLES } from "../routes/RequireRole";
import MainLayout from "../layout/mainLayout";

import Login from "../pages/Login/Login";
import Signup from "../pages/Signup/Signup";
import Dashboard from "../pages/Dashboard/Dashboard";
import SubmissionsPage from "../pages/Submissions/Submissions";
import AssessmentFlow from "../components/AssessmentFlow/AssessmentFlow";
import ReviewQueue from "../pages/ReviewQueue/ReviewQueue";
import SubmissionContent from "../pages/ReviewPage/SubmissionContent";
import PracticeLeadDashboard from "../pages/Dashboard/PracticeLeadDashboard";
import AssignmentReviewSummary from "../pages/AssignmentReviewSummary/AssignmentReviewSummary";


import AdminDashboard from "../pages/Admin/AdminDashboard";
import AssignReviewer from "../pages/Admin/AssignReviewer";
import DashboardOverview from "../pages/Admin/DashboardOverview";

const FallbackRoute = () => {
  const { user, token } = useSelector((state: RootState) => state.auth);
  const role = user?.role?.toLowerCase();

  if (token && role) {
    if (role === "consultant" || role === "sme") {
      return <Navigate to="/dashboard" replace />;
    }
    
    if (role === "admin") {
      return <Navigate to="/admin/dashboard" replace />;
    }
    if (role === "lead" || role === "practice lead") {
      return <Navigate to="/practice-lead/dashboard" replace />;
    }
  }

  return <Navigate to="/login" replace />;
};

const AppRoutes = () => (
  <Routes>
    <Route
      path="/login"
      element={
        <AuthenticatedRoute>
          <Login />
        </AuthenticatedRoute>
      }
    />
    <Route
      path="/signup"
      element={
        <AuthenticatedRoute>
          <Signup />
        </AuthenticatedRoute>
      }
    />

    <Route element={<ProtectedRoute />}>
      <Route element={<MainLayout />}>
        <Route
          path="/dashboard"
          element={
            <RequireRole
              roles={[ROLES.CONSULTANT, ROLES.SME, ROLES.LEAD, ROLES.ADMIN]}
            >
              <Dashboard />
            </RequireRole>
          }
        />

        <Route
          path="/submissions"
          element={
            <RequireRole roles={[ROLES.CONSULTANT, ROLES.SME]}>
              <SubmissionsPage />
            </RequireRole>
          }
        />

        <Route
          path="/assignment/:id"
          element={
            <RequireRole roles={[ROLES.CONSULTANT, ROLES.SME]}>
              <AssessmentFlow />
            </RequireRole>
          }
        />

        <Route
          path="/submission/:submissionId"
          element={
            <RequireRole roles={[ROLES.SME, ROLES.ADMIN, ROLES.CONSULTANT]}>
              <AssignmentReviewSummary />
            </RequireRole>
          }
        />

        <Route
          path="/review-queue"
          element={
            <RequireRole roles={[ROLES.SME, ROLES.ADMIN]}>
              <ReviewQueue />
            </RequireRole>
          }
        />

        <Route
          path="/review/:submissionId"
          element={
            <RequireRole roles={[ROLES.SME, ROLES.ADMIN]}>
              <SubmissionContent />
            </RequireRole>
          }
        />

        <Route
          path="/practice-lead/dashboard"
          element={
            <RequireRole roles={["lead", "admin"]}>
              <PracticeLeadDashboard />
            </RequireRole>
          }
        />

        
        <Route
          path="/admin/dashboard"
          element={
            <RequireRole roles={[ROLES.ADMIN]}>
              <AdminDashboard />
            </RequireRole>
          }
        />
        <Route
          path="/admin/assign-reviewer"
          element={
            <RequireRole roles={[ROLES.ADMIN]}>
              <AssignReviewer />
            </RequireRole>
          }
        />
        <Route
          path="/admin/overview"
          element={
            <RequireRole roles={[ROLES.ADMIN]}>
              <DashboardOverview />
            </RequireRole>
          }
        />
      </Route>
    </Route>

    <Route path="*" element={<FallbackRoute />} />
  </Routes>
);

export default AppRoutes;