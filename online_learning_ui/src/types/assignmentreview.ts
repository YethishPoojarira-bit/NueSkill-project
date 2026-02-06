

export interface Option {
  optionId: string;
  optionText: string;
  isSelected: boolean;
  isCorrect: boolean;
}

export interface QuestionReview {
  questionId: string;
  questionText: string;
  questionType: string;
  selectedAnswer: string;
  correctOptionId?: string | null;
  options: Option[];
  marksObtained: number;
  feedback: string;

}

export interface AssignmentReview {
  submissionId: string;
  employeeId: string;
  employeeName: string;
  assignmentTitle: string;
  questionReviews: QuestionReview[];
}
