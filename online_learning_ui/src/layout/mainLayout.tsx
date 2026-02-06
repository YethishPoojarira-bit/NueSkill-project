import { Outlet, useLocation } from "react-router-dom";
import Header from "../components/Header/Header";
import { Box } from "@mui/material";
import { useSelector } from "react-redux";
import type { RootState } from "../redux/store";
import "./MainLayout.css";
 
const MainLayout = () => {
  const location = useLocation();
  const { user } = useSelector((state: RootState) => state.auth);
  const userRole = user?.role?.toLowerCase().trim() || "";
  const isAuthenticated = Boolean(user && userRole);
 
  const hideHeaderRoutes = ["/login", "/signup"];
  const shouldShowHeader =
    isAuthenticated && !hideHeaderRoutes.includes(location.pathname);
 
  return (
    <Box className="layout-root">
      {shouldShowHeader && <Header />}
 
      <Box
        component="main"
        className="main-content"
        sx={{
          pt: shouldShowHeader ? 2 : 0,
        }}
      >
        <Outlet />
      </Box>
    </Box>
  );
};
 
export default MainLayout;
 
 