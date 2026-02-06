import React, { useEffect, useState, useCallback, useMemo } from "react";
import {
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  LinearProgress,
  Typography,
} from "@mui/material";
import { AccessTime } from "@mui/icons-material";
import { useDispatch, useSelector } from "react-redux";
import { useParams, useNavigate } from "react-router-dom";
import axios from "axios";
 
import type { RootState, AppDispatch } from "../../redux/store";
import {
  setQuestions,
  answerQuestion,
  nextQuestion,
  prevQuestion,
  completeAssessment,
} from "../../redux/slice/assessmentSlice";
import { startExam, endExam } from "../../redux/slice/examSlice";
import QuestionRenderer from "../QuestionRenderer/QuestionRenderer";
import type { Question } from "../../types/types";
import { createSubmission } from "../../services/submissionService";
import "./AssessmentFlow.css";
import "./AssessmentButtons.css";
 
type AnswerValue = string | { link: string; notes?: string };


const sortQuestions = (questions: Question[]): Question[] => {
  const order: Record<string, number> = { MCQ: 1, FreeText: 2, GitHubLink: 3 };
  return [...questions].sort((a, b) => (order[a.type] || 99) - (order[b.type] || 99));
};
 
const AssessmentFlow: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const assessmentId = id ?? "";
  const dispatch = useDispatch<AppDispatch>();
  const navigate = useNavigate();
 
  const { questions, currentIndex, answers, completed } = useSelector(
    (state: RootState) => state.assessment
  );
  const { user } = useSelector((state: RootState) => state.auth);
 
  const [loading, setLoading] = useState(true);
  const [timeLeft, setTimeLeft] = useState(30 * 60); 
  const [confirmExit, setConfirmExit] = useState(false);
  const [confirmSubmit, setConfirmSubmit] = useState(false);
  const [submitting, setSubmitting] = useState(false);
 
  const isValidGuid = useCallback(
  (value: string) =>
    /^[0-9a-fA-F-]{36}$/.test(value),
  []
  );

  useEffect(() => {
    const loadQuestions = async (): Promise<void> => {
      try {
       const apiUrl = import.meta.env.VITE_API_GET_ALL_QUESTIONS;
        const response = await axios.get<Question[]>(apiUrl, {
        params: {
          assignmentId: assessmentId,
          "api-version": 1,
        },
      });
        dispatch(setQuestions(sortQuestions(response.data)));

      } catch (err: any) {
        console.error("Failed to load questions:", err.response?.data || err.message);
      } finally {
        setLoading(false);
      }
    };
 
    if (isValidGuid(assessmentId)) {
      dispatch(startExam(assessmentId));
      loadQuestions();
    } else {
      console.error("Invalid assessment ID:", assessmentId);
      setLoading(false);
    }
 
    const handleBeforeUnload = (e: BeforeUnloadEvent) => {
      e.preventDefault();
      e.returnValue = "Leaving will discard your progress.";
    };
 
    const handlePopState = (e: PopStateEvent) => {
      e.preventDefault();
      setConfirmExit(true);
      window.history.pushState(null, "", window.location.href);
    };
 
    window.addEventListener("beforeunload", handleBeforeUnload);
    window.addEventListener("popstate", handlePopState);
    window.history.pushState(null, "", window.location.href);
 
    return () => {
      window.removeEventListener("beforeunload", handleBeforeUnload);
      window.removeEventListener("popstate", handlePopState);
      dispatch(endExam());
    };
  }, [assessmentId, dispatch, isValidGuid]);
 
  useEffect(() => {
    if (loading || questions.length === 0 || completed) return;
    if (timeLeft <= 0) {
      handleSubmit();
      return;
    }
    const timer = setInterval(() => setTimeLeft((prev) => prev - 1), 1000);
    return () => clearInterval(timer);
  }, [loading, questions.length, completed, timeLeft]);
 
  const formatTime = useCallback((sec: number) => {
    const min = Math.floor(sec / 60)
      .toString()
      .padStart(2, "0");
    const secStr = (sec % 60).toString().padStart(2, "0");
    return `${min}:${secStr}`;
  }, []);
 
  const handleAnswer = useCallback(
    (questionId: string, answer: AnswerValue) => {
      dispatch(answerQuestion({ id: questionId, answer }));
    },
    [dispatch]
  );

const handleSubmit = useCallback(async () => {
  setConfirmSubmit(false);
  setSubmitting(true);

  try {
    const employeeId = user?.employeeId;
    if (!employeeId || !assessmentId) {
      setSubmitting(false);
      return;
    }

    const responses = Object.entries(answers).map(([questionId, ans]) => {
      if (typeof ans === "string") {
        return {
          questionId,
          responseText: ans,
        };
      } else if (typeof ans === "object" && ans !== null) {
        return {
          questionId,
          gitHubUrl: ans.link || "",
          notes: ans.notes || "",
        };
      } else if (typeof ans === "number") {
        return {
          questionId,
          selectedOption: ans,
        };
      } else {
        return { questionId };
      }
    });

  

    const result = await createSubmission({
      assignmentId: assessmentId,
      employeeId: String(employeeId),
      employeeName: user?.name || "",
      status: 1,
      responses,
    });

 

    dispatch(completeAssessment());
    dispatch(endExam());
    navigate("/dashboard");
  } catch (error: any) {
    console.error("Error submitting assessment:", error);
  } finally {
    setSubmitting(false);
  }
}, [assessmentId, answers, dispatch, navigate, user]);

  const handleExitConfirm = useCallback(() => {
    setConfirmExit(false);
    dispatch(endExam());
    navigate("/dashboard");
  }, [dispatch, navigate]);
 
  const handleCancelExit = useCallback(() => setConfirmExit(false), []);
  const handleOpenConfirm = useCallback(() => setConfirmSubmit(true), []);
  const handleCancelConfirm = useCallback(() => setConfirmSubmit(false), []);
 
  const currentQuestion = useMemo(() => questions[currentIndex], [questions, currentIndex]);
  const progress = useMemo(
    () => ((currentIndex + 1) / (questions.length || 1)) * 100,
    [currentIndex, questions.length]
  );
 
  const currentAnswer = answers[currentQuestion?.questionId];
  const isAnswered =
    typeof currentAnswer === "string"
      ? currentAnswer.trim() !== ""
      : Boolean(currentAnswer?.link?.trim());
 
  if (loading)
    return (
      <Box textAlign="center" mt="40vh" color="white">
        <CircularProgress color="inherit" />
        <Typography mt={2}>Loading questions...</Typography>
      </Box>
    );
 
  if (questions.length === 0)
    return (
      <Typography textAlign="center" color="white" mt="40vh" fontSize="1.2rem">
        No questions found for this assessment.
      </Typography>
    );
 
  if (completed)
    return (
      <Box textAlign="center" color="white" mt="40vh" fontSize="1.3rem">
        Assessment Completed!
        <br />
        Thank you for your submission.
      </Box>
    );
 
  return (
    <>
      <Box className="assessment-container">
        <Card className="assessment-card">
          <CardContent>
            <Box className="assessment-header">
              <Typography variant="body2">
                Progress {currentIndex + 1}/{questions.length}
              </Typography>
              <Typography
                variant="body2"
                className={`assessment-time ${timeLeft <= 60 ? "warning" : ""}`}
              >
                <AccessTime className="timer-icon" /> Time left: {formatTime(timeLeft)}
              </Typography>
            </Box>
 
            <LinearProgress
              variant="determinate"
              value={progress}
              className="assessment-progress"
            />
 
            <Box className="assessment-content">
              <Typography variant="h5" className="assessment-question">
                Question {currentIndex + 1}: {currentQuestion?.questionText}
              </Typography>
 
              <QuestionRenderer
                question={currentQuestion}
                value={answers[currentQuestion.questionId] || ""}
                onAnswer={(ans) => handleAnswer(currentQuestion.questionId, ans)}
              />
            </Box>
 
            <Box className="assessment-buttons">
              <Button
                className="assessment-prev"
                onClick={() => dispatch(prevQuestion())}
                disabled={currentIndex === 0}
              >
                Previous
              </Button>
 
              <Button
                className="assessment-next"
                variant="contained"
                color="primary"
                onClick={
                  currentIndex === questions.length - 1
                    ? handleOpenConfirm
                    : () => dispatch(nextQuestion())
                }
                disabled={!isAnswered || submitting}
              >
                {currentIndex === questions.length - 1 ? "Finish" : "Next"}
              </Button>
            </Box>
          </CardContent>
        </Card>
      </Box>
 
      <Dialog open={confirmSubmit} onClose={handleCancelConfirm} aria-labelledby="submit-dialog">
        <DialogTitle id="submit-dialog">Submit Assessment?</DialogTitle>
        <DialogContent>
          <Typography>
            Are you sure you want to submit your assessment? Once submitted, your answers cannot be
            changed.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCancelConfirm}>Cancel</Button>
          <Button
            onClick={handleSubmit}
            color="success"
            variant="contained"
            disabled={submitting}
          >
            {submitting ? "Submitting..." : "Yes, Submit"}
          </Button>
        </DialogActions>
      </Dialog>
 
      <Dialog open={confirmExit} onClose={handleCancelExit} aria-labelledby="exit-dialog">
        <DialogTitle id="exit-dialog">Leave Assessment?</DialogTitle>
        <DialogContent>
          <Typography>
            Are you sure you want to exit? Your progress will not be saved.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCancelExit}>Cancel</Button>
          <Button onClick={handleExitConfirm} color="error" variant="contained">
            Exit
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
};
 
export default AssessmentFlow;
 
  