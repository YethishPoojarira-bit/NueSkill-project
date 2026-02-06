export const ROLES = {
  CONSULTANT: "consultant",
  SME: "sme",
  LEAD: "lead",
} as const;

export type Role = (typeof ROLES)[keyof typeof ROLES];
