import { createSlice, type PayloadAction } from "@reduxjs/toolkit";
import type { Question } from "../../types/types";

type AnswerValue = string | { link: string; notes?: string };

interface AssessmentState {
  questions: Question[];
  currentIndex: number;
  answers: Record<string, AnswerValue>; 
  completed: boolean;
  started: boolean;
}


const initialState: AssessmentState = {
  questions: [],
  currentIndex: 0,
  answers: {},
  completed: false,
  started: false,
};

const assessmentSlice = createSlice({
  name: "assessment",
  initialState,
  reducers: {
   
    setQuestions(state, action: PayloadAction<Question[]>) {
      state.questions = action.payload;
      state.started = true;
      state.completed = false;
      state.currentIndex = 0;
      state.answers = {};
    },

    
    answerQuestion(
      state,
      action: PayloadAction<{ id: string; answer: AnswerValue }>
    ) {
      state.answers[action.payload.id] = action.payload.answer;
    },

    
    nextQuestion(state) {
      if (state.currentIndex < state.questions.length - 1) {
        state.currentIndex++;
      }
    },

   
    prevQuestion(state) {
      if (state.currentIndex > 0) {
        state.currentIndex--;
      }
    },

    
    completeAssessment(state) {
      state.completed = true;
    },

   
    resetAssessment() {
      return initialState;
    },
  },
});

export const {
  setQuestions,
  answerQuestion,
  nextQuestion,
  prevQuestion,
  completeAssessment,
  resetAssessment,
} = assessmentSlice.actions;

export default assessmentSlice.reducer;
