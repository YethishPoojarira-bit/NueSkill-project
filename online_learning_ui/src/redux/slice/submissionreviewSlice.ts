import { createSlice, createAsyncThunk, PayloadAction } from "@reduxjs/toolkit";
import type { SubmissionReview } from "../../types/types";
import { getSubmissionReview as fetchSubmissionReview } from "../../services/submissionService";


export const fetchSubmissionReviewById = createAsyncThunk(
  "submissionReview/fetchSubmissionReviewById",
  async (
    { submissionId, employeeId }: { submissionId: string; employeeId: string },
    { rejectWithValue }
  ) => {
    try {
      const data = await fetchSubmissionReview(submissionId, employeeId);
      return data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);
interface SubmissionReviewState {
  submission: SubmissionReview | null;
  loading: boolean;
  error: string | null;
}


const initialState: SubmissionReviewState = {
  submission: null,
  loading: false,
  error: null,
};
const submissionReviewSlice = createSlice({
  name: "submissionReview",
  initialState,
  reducers: {
    clearSubmission: (state) => {
      state.submission = null;
      state.loading = false;
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchSubmissionReviewById.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(
        fetchSubmissionReviewById.fulfilled,
        (state, action: PayloadAction<SubmissionReview>) => {
          state.loading = false;
          state.submission = action.payload;
        }
      )
      .addCase(fetchSubmissionReviewById.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });
  },
});


export const { clearSubmission } = submissionReviewSlice.actions;
export default submissionReviewSlice.reducer;
