import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

interface AssessmentState {
  isAssessmentActive: boolean;
  currentAssessmentId: string | null;
}

const initialState: AssessmentState = {
  isAssessmentActive: false,
  currentAssessmentId: null,
};

const assessmentSlice = createSlice({
  name: "assessment",
  initialState,
  reducers: {
    startExam(state, action: PayloadAction<string>) {
      state.isAssessmentActive = true;
      state.currentAssessmentId = action.payload;
    },
    endExam(state) {
      state.isAssessmentActive = false;
      state.currentAssessmentId = null;
    },
  },
});

export const { startExam, endExam } = assessmentSlice.actions;
export default assessmentSlice.reducer;
