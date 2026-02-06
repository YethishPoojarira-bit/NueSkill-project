import axios from "axios";
import type { ReviewQueueResponse, ReviewDetails } from "../types/review";

const BASE_URL = import.meta.env.VITE_API_GET_REVIEW;

export interface ReviewQueueParams {
  reviewerId: string;
  page?: number;
  limit?: number;
  search?: string;
  practiceId?: string;
  skillId?: string;
  status?: string;
}

export interface GenerateAIFeedbackPayload {
  questionText: string;
  responseText: string;
  gitHubURL?: string;
  score: number | string;
  maxScore: number;
  submissionId?: string;
}

export interface GenerateAIFeedbackResponse {
  feedback: string;
  score?: number;  
  reasoning?: string;  
  message?: string;
  success?: boolean;
  error?: string;
}

export const getReviewQueue = async (params: ReviewQueueParams): Promise<ReviewQueueResponse> => {
  const { reviewerId, ...queryParams } = params;
  
  const cleanParams: Record<string, any> = {};
  Object.entries(queryParams).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      cleanParams[key] = value;
    }
  });
  
  const response = await axios.get(`${BASE_URL}/queue/${reviewerId}`, {
    params: cleanParams,
  });
  
  return response.data;
};

export const getReviewDetails = async (submissionId: string): Promise<ReviewDetails> => {
  const response = await axios.get(`${BASE_URL}/details/${submissionId}`, {
    params: { "api-version": 1 },
  });
  return response.data;
};

export const submitAllReviews = async (payload: any, reviewerId: string) => {
  const response = await axios.post(
    `${BASE_URL}/submit`,
    payload,
    {
      params: { "api-version": 1 },
      headers: { ReviewerId: reviewerId },
    }
  );
  return response.data;
};

export const generateAIFeedback = async (
  payload: GenerateAIFeedbackPayload,
  reviewerId: string
): Promise<GenerateAIFeedbackResponse> => {
  // Call Python directly
   const apiUrl = import.meta.env.VITE_CHATBOT_URL;
  
  const response = await axios.post(
    `${apiUrl}/api/v1/generate-feedback`, 
    {
      question: payload.questionText,
      response: payload.responseText,
      github_url: payload.gitHubURL,
      score: 0,
      max_score: payload.maxScore
    },
    {
      headers: {
        "Content-Type": "application/json",
        // Optional: If you need to pass reviewer ID for logging
        "X-Reviewer-Id": reviewerId
      },
    }
  );

  return response.data;
};