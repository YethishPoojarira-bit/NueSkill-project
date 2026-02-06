import React, { useState, useRef } from "react";
import {
  Badge,
  IconButton,
  Stack,
  Paper,
  ClickAwayListener,
} from "@mui/material";
import NotificationsIcon from "@mui/icons-material/Notifications";
import Popper from "@mui/material/Popper";
import { useNotifications } from "../../hooks/useNotifications";
import { useSmeNotifications } from "../../hooks/useSmeNotifications";
import { useSelector } from "react-redux";
import { RootState } from "../../redux/store";
import { useNavigate } from "react-router-dom";
import "./notification.css";
import { ROLES } from "../../constants/roles";


const Notification: React.FC = () => {
  const { user } = useSelector((state: RootState) => state.auth);
  const userRole = user?.role;

  const { notifications } =
    userRole?.toLowerCase() === ROLES.SME
      ? useSmeNotifications()
      : useNotifications();

  const [open, setOpen] = useState(false);
  const anchorRef = useRef<HTMLButtonElement | null>(null);
  const arrowRef = useRef<HTMLSpanElement | null>(null);
  const [expandedIndex, setExpandedIndex] = useState<number | null>(null);
  const navigate = useNavigate();

  const handleToggle = () => setOpen((prev) => !prev);
  const handleClose = () => {
    setOpen(false);
    setExpandedIndex(null);
  };

  const toggleExpand = (index: number) =>
    setExpandedIndex((prev) => (prev === index ? null : index));

 
 const handleNotificationClick = (notif: any, index: number) => {
  toggleExpand(index);

  if (!notif.submissionId) return;

  const role = userRole?.toLowerCase();
  const message = notif.message?.toLowerCase() || "";
  const type = notif.type?.toLowerCase() || "";


  if (
    role === ROLES.SME  &&
    (type.includes("newsubmissionassigned") ||
      type.includes("newassignment") ||
      message.includes("assigned a new submission to review") ||
      message.includes("submission assigned"))
  ) {
    navigate(`/review/${notif.submissionId}`);
  } else {
    navigate(`/submission/${notif.submissionId}`);
  }

  handleClose();
};


  return (
    <>
      <IconButton
        ref={anchorRef}
        onClick={handleToggle}
        className="notification-button"
      >
        <Badge badgeContent={notifications.length} color="error">
          <NotificationsIcon />
        </Badge>
      </IconButton>

      <Popper
        open={open}
        anchorEl={anchorRef.current}
        placement="bottom-end"
        modifiers={[
          {
            name: "arrow",
            enabled: true,
            options: { element: arrowRef.current },
          },
          { name: "offset", options: { offset: [0, 10] } },
        ]}
        className="notification-popper"
      >
        <span ref={arrowRef} className="notification-arrow" />

        <ClickAwayListener onClickAway={handleClose}>
          <Paper className="notification-menu-paper">
            <Stack className="notification-stack">
              {notifications.length === 0 && (
                <div className="notification-item">No notifications</div>
              )}

              {notifications.map((notif, idx) => {
                const isExpanded = expandedIndex === idx;
                const isLong = notif.message.length > 50;

                const createdAt = new Date(notif.createdAt);
                const date = createdAt.toLocaleDateString();
                const time = createdAt.toLocaleTimeString([], {
                  hour: "2-digit",
                  minute: "2-digit",
                });

                return (
                  <div
                    key={idx}
                    className="notification-item"
                    onClick={() => handleNotificationClick(notif, idx)}
                  >
                    <div
                      className={`notification-message ${
                        isExpanded ? "expanded" : ""
                      }`}
                    >
                      {notif.message}
                    </div>

                    {isLong && (
                      <span
                        className="toggle-button"
                        onClick={(e) => {
                          e.stopPropagation();
                          toggleExpand(idx);
                        }}
                      >
                        {isExpanded ? "Show less" : "Show more"}
                      </span>
                    )}

                    <div className="notification-time">
                      <span>{date}</span>
                      <span>{time}</span>
                    </div>
                  </div>
                );
              })}
            </Stack>
          </Paper>
        </ClickAwayListener>
      </Popper>
    </>
  );
};

export default Notification;
