import { Navigate } from "react-router-dom";
import { useSelector } from "react-redux";
import type { JSX } from "react";

const AuthenticatedRoute = ({ children }: { children: JSX.Element }) => {
  const { user } = useSelector((state: any) => state.auth);

  if (user) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

export default AuthenticatedRoute;
