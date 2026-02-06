import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import {
  getReviewQueue,
  getReviewDetails,
  submitAllReviews,
  ReviewQueueParams,
} from "../../services/reviewService";
import type { ReviewState } from "../../types/review";

const initialState: ReviewState = {
  queue: [],
  details: null,
  loading: false,
  error: null,
  submitting: false,
  submitMessage: null,
  totalCount: 0,
  totalPages: 0,
  currentPage: 1,
};

export const fetchReviewQueue = createAsyncThunk(
  "review/fetchQueue",
  async (params: ReviewQueueParams, { rejectWithValue }) => {
    try {
      const res = await getReviewQueue(params);
      return res;
    } catch (err: any) {
      return rejectWithValue(err.response?.data?.message || "Failed to fetch review queue");
    }
  }
);

export const fetchReviewDetails = createAsyncThunk(
  "review/fetchDetails",
  async (submissionId: string, { rejectWithValue }) => {
    try {
      const res = await getReviewDetails(submissionId);
      return res;
    } catch (err: any) {
      return rejectWithValue(err.response?.data?.message || "Failed to fetch review details");
    }
  }
);

export const submitAllReviewFeedbacks = createAsyncThunk(
  "review/submitAll",
  async (
    { payload, reviewerId }: { payload: any; reviewerId: string },
    { rejectWithValue }
  ) => {
    try {
      const res = await submitAllReviews(payload, reviewerId);
      return res;
    } catch (err: any) {
      return rejectWithValue(err.response?.data?.message || "Failed to submit reviews");
    }
  }
);

const reviewSlice = createSlice({
  name: "review",
  initialState,
  reducers: {
    clearReviewDetails: (state) => {
      state.details = null;
      state.error = null;
    },
    clearSubmitMessage: (state) => {
      state.submitMessage = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchReviewQueue.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchReviewQueue.fulfilled, (state, action) => {
        state.loading = false;
        state.queue = action.payload.data;
        state.totalCount = action.payload.totalCount;
        state.totalPages = action.payload.totalPages;
        state.currentPage = action.payload.currentPage;
      })
      .addCase(fetchReviewQueue.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      .addCase(fetchReviewDetails.pending, (state) => {
        state.loading = true;
        state.error = null;
        state.details = null;
      })
      .addCase(fetchReviewDetails.fulfilled, (state, action) => {
        state.loading = false;
        state.details = action.payload;
      })
      .addCase(fetchReviewDetails.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
        state.details = null;
      })

      .addCase(submitAllReviewFeedbacks.pending, (state) => {
        state.submitting = true;
        state.error = null;
        state.submitMessage = null;
      })
      .addCase(submitAllReviewFeedbacks.fulfilled, (state) => {
        state.submitting = false;
        state.submitMessage = "Reviews submitted successfully!";
      })
      .addCase(submitAllReviewFeedbacks.rejected, (state, action) => {
        state.submitting = false;
        state.error = action.payload as string;
        state.submitMessage = "Failed to submit reviews.";
      });
  },
});

export const { clearReviewDetails, clearSubmitMessage } = reviewSlice.actions;
export default reviewSlice.reducer;