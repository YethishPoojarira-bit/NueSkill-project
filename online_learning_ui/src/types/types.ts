
export enum QuestionType {
  MCQ = "MCQ",
  FreeText = "FreeText",
  GitHubLink = "GitHub",
}
 
export interface Option {
  optionId: string;
  optionText: string;
  isCorrect: boolean;
  isSelected?: boolean;
}
 
export interface Question {
  questionId: string;
  assignmentId: string;
  questionText: string;
  type: QuestionType;
  difficultyLevel?: string | null;
  skillId: string;
  skillName: string;
  createdAt?: string;
  updatedAt?: string;
  options: Option[];
}

export interface Response {
  responseId?: string;
  questionId: string;
  selectedOption?: number;
  responseText?: string;
  gitHubUrl?: string;
  notes?: string;
  selectedAnswer?: string;
}
 
export interface Submission {
  submissionId: string;
  title: string;
  type: string;
  submittedAt: string;
  status: string | number;
  responses?: Response[];
  employeeId?: string;
  score?: number;
}
 
export interface SubmissionResponse {
  questionId: string;
  selectedOption?: number;
  responseText?: string;
  gitHubUrl?: string;
  notes?: string;
}
 
export interface CreateSubmissionPayload {
  assignmentId: string;
  employeeId: string;
  employeeName: string;
  smeId?: string;
  status?: number | string;
  responses: SubmissionResponse[];
}
 
export interface QuestionReview {
  questionId: string;
  questionText: string;
  questionType: QuestionType;
  selectedAnswer: string;
  correctOptionId?: string | null;
  options: Option[];
  marksObtained: number;
  feedback: string;
  responseText?: string;
  githubUrl?: string;
  maxScore: number;
}
 
export interface SubmissionReview {
  submissionId: string;
  employeeId: string;
  employeeName: string;
  assignmentTitle: string;
  questionReviews: QuestionReview[];
}
 
export type AssignmentReview = SubmissionReview;
 
export interface SubmissionsState {
  submissions: Submission[];
  selectedSubmission?: Submission;
  loading?: boolean;
  error?: string | null;
}
 
export interface SubmissionReviewState {
  submission: SubmissionReview | null;
  loading: boolean;
  error: string | null;
}
 
export const initialState: SubmissionReviewState = {
  submission: null,
  loading: false,
  error: null,
};