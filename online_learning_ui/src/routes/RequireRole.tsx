import { Navigate } from "react-router-dom";
import { useSelector } from "react-redux";
import type { RootState } from "../redux/store";
import type { JSX } from "react";

export type Role = "consultant" | "sme" | "lead" | "admin";

export const ROLES = {
  CONSULTANT: "consultant",
  SME: "sme",
  LEAD: "lead",
  ADMIN: "admin",
} as const;

interface RequireRoleProps {
  children: JSX.Element;
  roles: Role[];
}

export default function RequireRole({ children, roles }: RequireRoleProps) {
  const { user } = useSelector((state: RootState) => state.auth);

  if (!user) return <Navigate to="/login" replace />;

  const role = user.role?.toLowerCase() as Role | undefined;

  if (!role || !roles.includes(role)) {
    if (import.meta.env.DEV) {
      console.warn(
        `Access denied: required roles ${roles.join(", ")} but user has "${role || "none"}".`
      );
    }
    return <Navigate to="/unauthorized" replace />;
  }

  return children;
}
