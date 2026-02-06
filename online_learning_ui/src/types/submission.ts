
export enum SubmissionStatus {
  ReadyforReview = 1,
  InReview = 2,
  Reviewed = 3,
}

export interface Submission {
  submissionId: string;
  title: string;
  type: string;
  submittedAt: string;
  status: number | string;
}
