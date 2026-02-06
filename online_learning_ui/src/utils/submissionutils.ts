import { SubmissionStatus } from "../types/submission";

export const getStatusText = (status: SubmissionStatus | number | string): string => {
  const statusNum = typeof status === 'string' ? parseInt(status) : Number(status);
  
  switch (statusNum) {
    case SubmissionStatus.ReadyforReview:
    case 1:
      return "Ready for Review";
    case SubmissionStatus.InReview:
    case 2:
      return "In Review";
    case SubmissionStatus.Reviewed:
    case 3:
      return "Reviewed";
    default:
      return "Unknown";
  }
};

export const isReviewedStatus = (status: SubmissionStatus | number | string): boolean => {
  const statusNum = typeof status === 'string' ? parseInt(status) : Number(status);
  return statusNum === SubmissionStatus.Reviewed || statusNum === 3;
};

export const getStatusEnum = (statusText: string): SubmissionStatus | null => {
  const normalized = statusText.toLowerCase().replace(/\s+/g, '');
  
  switch (normalized) {
    case 'readyforreview':
      return SubmissionStatus.ReadyforReview;
    case 'inreview':
      return SubmissionStatus.InReview;
    case 'reviewed':
      return SubmissionStatus.Reviewed;
    default:
      return null;
  }
};