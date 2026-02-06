import axios from "axios";

const API_BASE = import.meta.env.VITE_API_GET_ALL_SUBMISSIONS;
const API_POST_BASE = import.meta.env.VITE_API_POST_ALL_SUBMISSIONS; 
const API_REVIEW_BASE = import.meta.env.VITE_API_GET_GRADE_SUMMARY;


export const fetchSubmissions = async (employeeId?: string) => {
  if (!employeeId) {
    console.warn("fetchSubmissions skipped: Employee ID is missing.");
    return null;
  }

  try {
    const { data } = await axios.get(API_BASE, {
      params: { employeeId, "api-version": 1 },
    });
    return data;
  } catch (error: any) {
    console.error("Error fetching submissions:", error.response?.data || error.message);
    throw error;
  }
};


export const createSubmission = async (data: {
  assignmentId: string;
  employeeId: string;
  employeeName?: string;
  status?: number | string;
  responses: {
    questionId: string;
    selectedOption?: number;
    responseText?: string;
    gitHubUrl?: string;
    notes?: string;
  }[];
}) => {
  if (!data.assignmentId || !data.employeeId) {
    throw new Error("Assignment ID and Employee ID are required to create submission.");
  }

  try {
    const payload = {
      assignmentId: data.assignmentId,
      employeeId: data.employeeId,
      employeeName: data.employeeName || "",
      status: data.status ?? 1,
      responses: data.responses.map(r => ({
        questionId: r.questionId,
        selectedOption: r.selectedOption,
        responseText: r.responseText,
        gitHubUrl: r.gitHubUrl,
        notes: r.notes,
      })),
    };

    const { data: responseData } = await axios.post(API_POST_BASE, payload, {
      headers: { "Content-Type": "application/json" },
      params: { "api-version": 1 },
    });

    return responseData;
  } catch (error: any) {
    console.error("Error submitting assessment:", error.response?.data || error.message);
    throw error;
  }
};


export const getSubmissionReview = async (submissionId?: string, employeeId?: string) => {
  if (!submissionId || !employeeId) {
    console.warn("getSubmissionReview skipped: Missing submissionId or employeeId.");
    return null;
  }

  try {
    const { data } = await axios.get(`${API_REVIEW_BASE}/${submissionId}`, {
      params: { employeeId, "api-version": 1 },
    });
    return data;
  } catch (error: any) {
    console.error("Error fetching submission review:", error.response?.data || error.message);
    throw error;
  }
};
