import React, { useEffect } from "react";
import { AppBar, Toolbar, Typography, Box, Button } from "@mui/material";
import { NavLink, useNavigate } from "react-router-dom";
import { useSelector } from "react-redux";
import type { RootState } from "../../redux/store";
import { ROLES } from "../../routes/RequireRole";
import UserProfile from "../UserProfile/UserProfile";
import NotificationBell from "../Notification/Notification";
import logo from "../../assets/icon.jpeg";
import "./header.css";
 
const Header = () => {
  const navigate = useNavigate();
  const { isAssessmentActive } = useSelector((state: RootState) => state.exam);
  const { user } = useSelector((state: RootState) => state.auth);
 
  const userRole = user?.role?.trim().toLowerCase() ?? "";
  const isLead = userRole === ROLES.LEAD || userRole === "practice lead";
  const isAdmin = userRole === "admin";
 
  const handleProtectedNavigation = (
    e: React.MouseEvent,
    path: string
  ): void => {
    if (isAssessmentActive) {
      e.preventDefault();
      return;
    }
    navigate(path);
  };
 
  if (!userRole) return null;
 
  const defaultPath =
    isAdmin
      ? "/admin/dashboard"
      : isLead
        ? "/practice-lead/dashboard"
        : "/dashboard";
 
  return (
    <AppBar position="fixed" className="app-bar">
      <Toolbar
        className={`toolbar ${isAssessmentActive ? "header-disabled" : ""}`}
      >
        <Box
          className="logo-box"
          onClick={(e) => handleProtectedNavigation(e, defaultPath)}
        >
          <img
            src={logo}
            alt="NeuSkill Logo"
            className={
              isAssessmentActive ? "logo-image-inactive" : "logo-image-active"
            }
          />
          <Typography
            variant="h6"
            onClick={(e) => handleProtectedNavigation(e, defaultPath)}
            className={isAssessmentActive ? "title-inactive" : "title-active"}
          >
            NeuSkill
          </Typography>
        </Box>
 
        <Box className="nav-buttons-box">
          {!isLead && !isAdmin && (
            <Button
              component={NavLink}
              to="/dashboard"
              onClick={(e) => handleProtectedNavigation(e, "/dashboard")}
              disabled={isAssessmentActive}
              className={
                isAssessmentActive
                  ? "nav-button-inactive"
                  : "nav-button-active"
              }
            >
              Dashboard
            </Button>
          )}
 
          {userRole === ROLES.CONSULTANT && (
            <Button
              component={NavLink}
              to="/submissions"
              onClick={(e) => handleProtectedNavigation(e, "/submissions")}
              disabled={isAssessmentActive}
              className={
                isAssessmentActive
                  ? "nav-button-inactive"
                  : "nav-button-active"
              }
            >
              My Submissions
            </Button>
          )}
 
          {userRole === ROLES.SME && (
            <>
              <Button
                component={NavLink}
                to="/submissions"
                onClick={(e) => handleProtectedNavigation(e, "/submissions")}
                disabled={isAssessmentActive}
                className={
                  isAssessmentActive
                    ? "nav-button-inactive"
                    : "nav-button-active"
                }
              >
                My Submissions
              </Button>
              <Button
                component={NavLink}
                to="/review-queue"
                onClick={(e) => handleProtectedNavigation(e, "/review-queue")}
                disabled={isAssessmentActive}
                className={
                  isAssessmentActive
                    ? "nav-button-inactive"
                    : "nav-button-active"
                }
              >
                Review Queue
              </Button>
            </>
          )}
 
          {isLead && (
            <Button
              component={NavLink}
              to="/practice-lead/dashboard"
              onClick={(e) =>
                handleProtectedNavigation(e, "/practice-lead/dashboard")
              }
              disabled={isAssessmentActive}
              className={
                isAssessmentActive
                  ? "nav-button-inactive"
                  : "nav-button-active"
              }
            >
              Dashboard
            </Button>
          )}
 
          {isAdmin && (
            <Button
              component={NavLink}
              to="/admin/dashboard"
              onClick={(e) => handleProtectedNavigation(e, "/admin/dashboard")}
              disabled={isAssessmentActive}
              className={
                isAssessmentActive
                  ? "nav-button-inactive"
                  : "nav-button-active"
              }
            >
              Admin
            </Button>
          )}
        </Box>
 
        <Box className="user-profile-box">
          <NotificationBell />
          <UserProfile />
        </Box>
      </Toolbar>
    </AppBar>
  );
};
 
export default Header;
 