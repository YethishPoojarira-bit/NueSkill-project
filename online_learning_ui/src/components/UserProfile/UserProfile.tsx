import React, { useState } from "react";
import {
  Avatar,
  Menu,
  MenuItem,
  Typography,
  Box,
  Divider,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Button,
} from "@mui/material";
import { useDispatch, useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import { signOut } from "firebase/auth";
import { auth } from "../../services/firebase";
import { logout } from "../../redux/slice/authSlice";
import type { RootState } from "../../redux/store";
import LogoutIcon from "@mui/icons-material/Logout";
import "./UserProfile.css";
 
const UserProfile: React.FC = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user } = useSelector((state: RootState) => state.auth);
 
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const [openDialog, setOpenDialog] = useState(false);
 
  const open = Boolean(anchorEl);
 
  const handleMenu = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };
 
  const handleClose = () => setAnchorEl(null);
 
  const handleLogoutClick = () => {
    handleClose();
    setOpenDialog(true); // show dialog
  };
 
  const handleDialogClose = () => setOpenDialog(false);
 
  const handleConfirmLogout = async () => {
    try {
      await signOut(auth);
      dispatch(logout());
      navigate("/login", { replace: true });
    } catch (err) {
      console.error("Logout failed:", err);
    } finally {
      setOpenDialog(false);
    }
  };
 
  const getInitial = () =>
    user?.firstName?.[0]?.toUpperCase() ||
    user?.email?.[0]?.toUpperCase() ||
    "U";
 
  return (
    <Box>
      {/* Avatar */}
      <Avatar onClick={handleMenu} className="user-avatar">
        {getInitial()}
      </Avatar>
 
      {/* Menu */}
      <Menu
        anchorEl={anchorEl}
        open={open}
        onClose={handleClose}
        container={document.body}
        disableScrollLock
        PaperProps={{
          className: "menu-paper",
          sx: { zIndex: 2000, ml: 1.5 },
        }}
        anchorOrigin={{
          vertical: "bottom",
          horizontal: "right",
        }}
        transformOrigin={{
          vertical: "top",
          horizontal: "right",
        }}
      >
        <Box className="user-box">
          <Typography variant="body2" className="user-name">
            {user?.firstName || user?.email?.split("@")[0]}
          </Typography>
        </Box>
 
        <Divider className="user-divider" />
 
        <MenuItem onClick={handleLogoutClick} className="menu-item">
          <LogoutIcon fontSize="small" />
          Logout
        </MenuItem>
      </Menu>
 
      <Dialog
        open={openDialog}
        onClose={handleDialogClose}
        PaperProps={{
          className: "logout-dialog",
        }}
      >
        <DialogTitle className="dialog-title">Confirm Logout</DialogTitle>
        <DialogContent className="dialog-content">
          <Typography variant="body2">
            Are you sure you want to log out of your account?
          </Typography>
        </DialogContent>
        <DialogActions className="dialog-actions">
          <Button onClick={handleDialogClose} className="dialog-button cancel">
            No, Go Back
          </Button>
          <Button
            onClick={handleConfirmLogout}
            className="dialog-button confirm"
            autoFocus
          >
            Yes, Logout
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};
 
export default UserProfile;
 
 