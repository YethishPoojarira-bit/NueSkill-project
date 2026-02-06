import React from "react";
import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useSelector } from "react-redux";
import type { RootState } from "../../redux/store";
import "./ProtectedRoute.css";

const ProtectedRoute: React.FC = () => {
  const { user, token } = useSelector((state: RootState) => state.auth);
  const { isAssessmentActive } = useSelector((state: RootState) => state.exam);
  const location = useLocation();

  const isAuthenticated = user && token;

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  const userRole = user?.role?.toLowerCase().trim();

  if (isAssessmentActive) {
    return <Outlet />;
  }

  if ((userRole === "lead" || userRole === "practice lead") && location.pathname !== "/practice-lead/dashboard") {
    return <Navigate to="/practice-lead/dashboard" replace />;
  }

  if (userRole === "admin" && !location.pathname.startsWith("/admin")) {
    return <Navigate to="/admin/dashboard" replace />;
  }

  return <Outlet />;
};

export default ProtectedRoute;