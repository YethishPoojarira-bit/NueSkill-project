import { SubmissionStatus } from "./submission";

export interface OptionResponse {
  optionText: string;
  isSelected: boolean;
  isCorrect: boolean;
}

export interface QuestionResponse {
  score: number;
  feedback: string;
  questionId: string;
  questionText: string;
  questionType: string;
  responseText: string | null;
  gitHubURL: string | null;
  options?: OptionResponse[];
  maxScore?: number;
}

export interface ReviewDetails {
  assignmentTitle: string;
  candidateName: string;
  questions: QuestionResponse[];
}

export interface ReviewQueueItem {
  submissionId: string;
  candidateName: string;
  assignmentTitle: string;
  submittedAt: string;
  status: SubmissionStatus; 
  submittedBy?: string;
}

export interface ReviewQueueResponse {
  data: ReviewQueueItem[];
  totalCount: number;
  totalPages: number;
  currentPage: number;
}

export interface ReviewState {
  queue: ReviewQueueItem[];
  details: ReviewDetails | null;
  loading: boolean;
  error: string | null;
  submitting: boolean;
  submitMessage: string | null;
  totalCount: number;
  totalPages: number;
  currentPage: number;
}




