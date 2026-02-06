
import { createSlice, type PayloadAction } from "@reduxjs/toolkit";
import {
  Submission,
  Response,
  SubmissionsState,
} from "../../types/types";

const initialState: SubmissionsState = {
  submissions: [],
  selectedSubmission: undefined,
  loading: false,
  error: null,
};

const submissionsSlice = createSlice({
  name: "submissions",
  initialState,
  reducers: {
    setSubmissions(state, action: PayloadAction<Submission[]>) {
      state.submissions = action.payload;
      state.loading = false;
      state.error = null;
    },

    addSubmission(state, action: PayloadAction<Submission>) {
      state.submissions.push(action.payload);
    },

    updateSubmissionResponses(
      state,
      action: PayloadAction<{ submissionId: string; responses: Response[] }>
    ) {
      const { submissionId, responses } = action.payload;
      const submission = state.submissions.find(
        (s) => s.submissionId === submissionId
      );
      if (submission) {
        submission.responses = responses;
      }
    },

    setSelectedSubmission(
      state,
      action: PayloadAction<Submission | undefined>
    ) {
      state.selectedSubmission = action.payload;
    },

    setLoading(state, action: PayloadAction<boolean>) {
      state.loading = action.payload;
    },

    setError(state, action: PayloadAction<string | null>) {
      state.error = action.payload;
      state.loading = false;
    },

    clearSubmissions(state) {
      state.submissions = [];
      state.selectedSubmission = undefined;
      state.loading = false;
      state.error = null;
    },

    updateSubmissionStatus(
      state,
      action: PayloadAction<{ submissionId: string; status: number; score?: number }>
    ) {
      const { submissionId, status, score } = action.payload;
      const submission = state.submissions.find((s) => s.submissionId === submissionId);
      if (submission) {
        submission.status = status;
        if (score !== undefined) {
          submission.score = score;
        }
      }
    },
  },
});

export const {
  setSubmissions,
  addSubmission,
  updateSubmissionResponses,
  setSelectedSubmission,
  setLoading,
  setError,
  clearSubmissions,
  updateSubmissionStatus,
} = submissionsSlice.actions;

export default submissionsSlice.reducer;