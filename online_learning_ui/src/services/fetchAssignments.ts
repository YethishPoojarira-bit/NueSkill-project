import axios from "axios";
import { useQuery } from "@tanstack/react-query";
import type { Assignment } from "../types/assignment";


const API_BASE = import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "");


export interface AssignmentFilters {
  id?: string;
  practicesId?: string | "All";
  skillId?: string | "All";
}

export const fetchAssignments = async (
  filters: AssignmentFilters = {}
): Promise<Assignment[]> => {
  try {
    const params = new URLSearchParams();

    if (filters.id && filters.id !== "All") {
      params.append("id", filters.id);
    }
    if (filters.practicesId && filters.practicesId !== "All") {
      params.append("practicesId", filters.practicesId);
    }
    if (filters.skillId && filters.skillId !== "All") {
      params.append("skillId", filters.skillId);
    }

    const url = `${API_BASE}/Assignments`;
    const response = await axios.get(url, { params });

    const data = response.data;

    if (!data) return [];
    return Array.isArray(data) ? data : [data];
  } catch (error) {
    console.error("[API ERROR] Failed to fetch assignments:", error);
    throw new Error("Unable to fetch assignments. Please try again later.");
  }
};

export const useAssignments = (filters: AssignmentFilters = {}) =>
  useQuery<Assignment[], Error>({
    queryKey: ["assignments", filters],
    queryFn: () => fetchAssignments(filters),
    staleTime: 5 * 60 * 1000, 
    retry: 1, 
    refetchOnWindowFocus: false, 
  });
