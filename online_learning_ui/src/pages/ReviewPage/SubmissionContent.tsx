declare global {
  interface Window {
    isAllowedNavigation?: boolean;
  }
}
 
import React, { useEffect, useState, useMemo } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import { fetchReviewDetails } from "../../redux/slice/reviewSlice";
import type { RootState, AppDispatch } from "../../redux/store";
import {
  Box,
  Typography,
  Paper,
  Link as MuiLink,
  TextField,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  IconButton,
} from "@mui/material";
import CloseIcon from '@mui/icons-material/Close';
import axios from "axios";
import { generateAIFeedback } from "../../services/reviewService";
import "./SubmissionContent.css";
import { QuestionResponse } from "../../types/review";
import { QuestionType } from "../../types/types";
import { isReviewedStatus } from "../../utils/submissionutils";
 
const SubmissionContent: React.FC = () => {
  const { submissionId } = useParams<{ submissionId: string }>();
  const navigate = useNavigate();
  const dispatch = useDispatch<AppDispatch>();
  const reviewerId = useSelector((state: RootState) => state.auth.user?.employeeId);
 
  const { details, loading, error, queue } = useSelector(
    (state: RootState) => state.review
  );
 
  const [scores, setScores] = useState<Record<string, string>>({});
  const [feedbacks, setFeedbacks] = useState<Record<string, string>>({});
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [currentPage, setCurrentPage] = useState(0);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);
  const [showExitDialog, setShowExitDialog] = useState(false);
  const [showSubmitDialog, setShowSubmitDialog] = useState(false);
  const [generatingFeedback, setGeneratingFeedback] = useState<Record<string, boolean>>({});
  const [feedbackError, setFeedbackError] = useState<Record<string, string>>({});
 
  const currentSubmission = useMemo(() => {
    if (!submissionId || !queue || queue.length === 0) return null;
    return queue.find((item) => item.submissionId === submissionId);
  }, [submissionId, queue]);
 
  const isReviewed = useMemo(() => {
    if (!currentSubmission?.status) return false;
    return isReviewedStatus(currentSubmission.status);
  }, [currentSubmission]);
 
  const handleBackToQueue = () => {
    window.isAllowedNavigation = true;
    navigate('/review-queue');
  };
 
  useEffect(() => {
    if (submissionId) {
      dispatch(fetchReviewDetails(submissionId));
     
      const submittedKey = `submitted_${submissionId}`;
      const alreadySubmitted = localStorage.getItem(submittedKey);
      if (alreadySubmitted) {
        setIsSubmitted(true);
        setSubmitting(true);
       
        const submittedDataKey = `submitted_data_${submissionId}`;
        const submittedData = localStorage.getItem(submittedDataKey);
        if (submittedData) {
          try {
            const data = JSON.parse(submittedData);
            setScores(data.scores || {});
            setFeedbacks(data.feedbacks || {});
          } catch (err) {
          }
        }
      }
    }
  }, [dispatch, submissionId]);
 
  useEffect(() => {
    if (submissionId && details?.questions?.length && !isSubmitted) {
      const draftKey = `draft_${submissionId}`;
      const savedDraft = localStorage.getItem(draftKey);
     
      if (savedDraft) {
        try {
          const draft = JSON.parse(savedDraft);
          if (draft.scores && Object.keys(draft.scores).length > 0) {
            setScores(draft.scores);
          }
          if (draft.feedbacks && Object.keys(draft.feedbacks).length > 0) {
            setFeedbacks(draft.feedbacks);
          }
        } catch (err) {
        }
      }
    }
  }, [submissionId, details, isSubmitted]);
 
  useEffect(() => {
    if (submissionId && !isSubmitted && (Object.keys(scores).length > 0 || Object.keys(feedbacks).length > 0)) {
      const draftKey = `draft_${submissionId}`;
      const draft = {
        scores,
        feedbacks,
        savedAt: new Date().toISOString(),
      };
 
      try {
        localStorage.setItem(draftKey, JSON.stringify(draft));
        setHasUnsavedChanges(true);
      } catch (err) {
      }
    }
  }, [scores, feedbacks, submissionId, isSubmitted]);
 
  useEffect(() => {
    const handleBeforeUnload = (e: BeforeUnloadEvent) => {
      if (hasUnsavedChanges && !isSubmitted && !window.isAllowedNavigation) {
        e.preventDefault();
        e.returnValue = "You have unsaved changes. Are you sure you want to leave?";
        setTimeout(() => {
          if (!window.isAllowedNavigation) {
            setShowExitDialog(true);
          }
        }, 100);
      }
    };
 
    const handleNavLinkClick = (e: MouseEvent) => {
      const target = e.target as HTMLElement;
     
      if (target.closest('[role="dialog"]') || target.closest('.MuiDialog-root')) {
        return;
      }
     
      const isNavLink = target.closest('a[href]') || target.closest('button');
      const isAllowedButton = target.closest('button')?.textContent?.includes('Previous') ||
                             target.closest('button')?.textContent?.includes('Next') ||
                             target.closest('button')?.textContent?.includes('Submit All Reviews') ||
                             target.closest('button')?.textContent?.includes('Generate AI Feedback') ||
                             target.closest('button')?.textContent?.includes('Generating...');
 
      if (isNavLink && !isAllowedButton && hasUnsavedChanges && !isSubmitted && !window.isAllowedNavigation) {
        e.preventDefault();
        e.stopPropagation();
        setShowExitDialog(true);
      }
    };
 
    const handlePopState = (e: PopStateEvent) => {
      if (hasUnsavedChanges && !isSubmitted && !window.isAllowedNavigation) {
        e.preventDefault();
        window.history.pushState(null, '', window.location.href);
        setShowExitDialog(true);
      }
    };
 
    const handleVisibilityChange = () => {
      if (!document.hidden && submissionId && details?.questions?.length && !isSubmitted) {
        const draftKey = `draft_${submissionId}`;
        const savedDraft = localStorage.getItem(draftKey);
       
        if (savedDraft) {
          try {
            const draft = JSON.parse(savedDraft);
            if (draft.scores) setScores(draft.scores);
            if (draft.feedbacks) setFeedbacks(draft.feedbacks);
          } catch (err) {
          }
        }
      }
    };
 
    window.addEventListener("beforeunload", handleBeforeUnload);
    document.addEventListener("click", handleNavLinkClick, true);
    window.addEventListener("popstate", handlePopState);
    document.addEventListener("visibilitychange", handleVisibilityChange);
 
    if (hasUnsavedChanges && !isSubmitted) {
      window.history.pushState(null, '', window.location.href);
    }
 
    return () => {
      window.removeEventListener("beforeunload", handleBeforeUnload);
      document.removeEventListener("click", handleNavLinkClick, true);
      window.removeEventListener("popstate", handlePopState);
      window.removeEventListener("visibilitychange", handleVisibilityChange);
    };
  }, [hasUnsavedChanges, isSubmitted, submissionId, details]);
 
  useEffect(() => {
    if (isReviewed || details?.questions?.length) {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }, [isReviewed, details]);
 
  const handleSaveAndExit = async () => {
    if (!submissionId || !details?.questions?.length) return;
 
    try {
      const reviews = details.questions.map((q) => ({
        questionId: q.questionId,
        score: q.questionType === QuestionType.MCQ ? getMCQScore(q) : Number(scores[q.questionId] || 0),
        feedback: feedbacks[q.questionId] || "",
      }));
 
      const payload = {
        submissionId,
        status: 2,
        reviews:[],
      };
 
      const apiUrl = import.meta.env.VITE_API_SUBMIT_ALL_REVIEWS;
 
      if (!apiUrl) throw new Error("API URL not configured");
      if (!reviewerId) throw new Error("Reviewer ID missing");
 
      await axios.post(apiUrl, payload, {
        headers: { ReviewerId: reviewerId, "Content-Type": "application/json" },
      });
 
      const draftKey = `draft_${submissionId}`;
      localStorage.setItem(
        draftKey,
        JSON.stringify({
          scores,
          feedbacks,
          savedAt: new Date().toISOString(),
        })
      );
 
      setHasUnsavedChanges(false);
      setShowExitDialog(false);
      window.isAllowedNavigation = true;
 
      setTimeout(() => navigate("/review-queue"), 500);
    } catch (err) {
    }
  };
 
  const handleDiscardAndExit = () => {
    try {
      if (submissionId) {
        const draftKey = `draft_${submissionId}`;
        localStorage.removeItem(draftKey);
      }
     
      setHasUnsavedChanges(false);
      setShowExitDialog(false);
      window.isAllowedNavigation = true;
     
      setTimeout(() => {
        navigate('/review-queue');
      }, 500);
     
    } catch (err) {
      setShowExitDialog(false);
    }
  };
 
  const handleCancelExit = () => {
    setShowExitDialog(false);
  };
 
  const { mcqQuestions, nonMcqQuestions, isPureMCQ, isMixed } = useMemo(() => {
    if (!details?.questions) {
      return { mcqQuestions: [], nonMcqQuestions: [], isPureMCQ: false, isMixed: false };
    }
 
    const mcq = details.questions.filter((q) => q.questionType === QuestionType.MCQ);
    const nonMcq = details.questions.filter(
      (q) => q.questionType === QuestionType.FreeText || q.questionType === QuestionType.GitHubLink
    );
 
    return {
      mcqQuestions: mcq,
      nonMcqQuestions: nonMcq,
      isPureMCQ: mcq.length > 0 && nonMcq.length === 0,
      isMixed: mcq.length > 0 && nonMcq.length > 0,
    };
  }, [details]);
 
  const pages = useMemo(() => {
    if (isPureMCQ) {
      return [mcqQuestions];
    } else if (isMixed) {
      return [mcqQuestions, ...nonMcqQuestions.map((q) => [q])];
    } else {
      return nonMcqQuestions.map((q) => [q]);
    }
  }, [isPureMCQ, isMixed, mcqQuestions, nonMcqQuestions]);
 
  const questionsToDisplay = useMemo(() => {
    if (isReviewed) {
      return details?.questions || [];
    }
    return pages[currentPage] || [];
  }, [isReviewed, details, pages, currentPage]);
 
  const totalPages = pages.length;
  const isLastPage = currentPage === totalPages - 1;
  const isFirstPage = currentPage === 0;
 
  const handleScoreChange = (qId: string, value: string) => {
    setScores((prev) => ({ ...prev, [qId]: value }));
   
    const question = details?.questions.find(q => q.questionId === qId) as QuestionResponse | undefined;
    const maxScore = question?.maxScore;
   
    if (value && value.trim() !== "") {
      const numValue = Number(value);
     
      if (isNaN(numValue) || numValue < 0) {
        setErrors((prev) => ({ ...prev, [qId]: "Enter a valid score (>= 0)" }));
      } else if (maxScore && numValue > maxScore) {
        setErrors((prev) => ({ ...prev, [qId]: `Score cannot exceed ${maxScore}` }));
      } else {
        setErrors((prev) => ({ ...prev, [qId]: "" }));
      }
    } else {
      setErrors((prev) => ({ ...prev, [qId]: "" }));
    }
  };
 
  const handleFeedbackChange = (qId: string, value: string) => {
    setFeedbacks((prev) => ({ ...prev, [qId]: value }));
    setErrors((prev) => ({ ...prev, [qId]: "" }));
  };

  const handleGenerateAIFeedback = async (question: QuestionResponse) => {
  const qId = question.questionId;
  setGeneratingFeedback((prev) => ({ ...prev, [qId]: true }));
  setFeedbackError((prev) => ({ ...prev, [qId]: "" }));

  try {
    const payload = {
      questionText: question.questionText,
      responseText: question.responseText || "",
      gitHubURL: question.gitHubURL || "",
      score: 0, // Don't send manually entered score to AI
      maxScore: question.maxScore || 0,
      submissionId: submissionId,
    };

    if (!reviewerId) {
      throw new Error("Reviewer ID missing");
    }

    const response = await generateAIFeedback(payload, reviewerId);
    
    // Check if response indicates failure
    if (response.success === false) {
      const errorMsg = response.message || response.error || "Failed to generate feedback. Please try again.";
      setFeedbackError((prev) => ({
        ...prev,
        [qId]: errorMsg,
      }));
      return;
    }
    
    const generatedFeedback = response.feedback || response.message || "";
    const generatedScore = response.score;

    if (generatedFeedback) {
      // Set both the feedback AND the AI-generated score
      setFeedbacks((prev) => ({ ...prev, [qId]: generatedFeedback }));
      
      // Set the AI-generated score
      if (generatedScore !== undefined && generatedScore !== null) {
        setScores((prev) => ({ ...prev, [qId]: generatedScore.toString() }));
      }
      
      setErrors((prev) => ({ ...prev, [qId]: "" }));
    } else {
      setFeedbackError((prev) => ({
        ...prev,
        [qId]: "Failed to generate feedback. Please try again.",
      }));
    }
  } catch (err) {
    let errorMessage = "Failed to generate feedback. Please try again.";
    if (axios.isAxiosError(err) && err.response?.data?.message) {
      errorMessage = err.response.data.message;
    } else if (axios.isAxiosError(err) && err.response?.data?.error) {
      errorMessage = err.response.data.error;
    } else if (err instanceof Error) {
      errorMessage = err.message;
    }
    setFeedbackError((prev) => ({ ...prev, [qId]: errorMessage }));
  } finally {
    setGeneratingFeedback((prev) => ({ ...prev, [qId]: false }));
  }
};
   
  const getMCQScore = (question: any): number => {
    const selectedOption = question.options?.find((opt: any) => opt.isSelected);
    return selectedOption?.isCorrect ? 1 : 0;
  };
 
  const validateCurrentPage = (): boolean => {
    const newErrors: Record<string, string> = {};
 
    questionsToDisplay.forEach((q) => {
      if (q.questionType !== QuestionType.MCQ) {
        const scoreValue = scores[q.questionId];
        const feedbackValue = feedbacks[q.questionId];
        const questionData = q as QuestionResponse;
        const maxScore = questionData.maxScore;
 
        if (!scoreValue || scoreValue.trim() === "") {
          newErrors[q.questionId] = "Score is required";
        } else if (isNaN(Number(scoreValue)) || Number(scoreValue) < 0) {
          newErrors[q.questionId] = "Enter a valid score (>= 0)";
        } else if (maxScore && Number(scoreValue) > maxScore) {
          newErrors[q.questionId] = `Score cannot exceed ${maxScore}`;
        }
 
        if (!feedbackValue || feedbackValue.trim() === "") {
          newErrors[q.questionId] = "Feedback is required";
        }
      }
    });
 
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return false;
    }
 
    return true;
  };
 
  const handleNext = () => {
    const hasNonMcq = questionsToDisplay.some((q) => q.questionType !== QuestionType.MCQ);
 
    if (hasNonMcq && !validateCurrentPage()) {
      return;
    }
 
    if (currentPage < totalPages - 1) {
      window.isAllowedNavigation = true;
      setTimeout(() => {
        window.isAllowedNavigation = false;
      }, 100);
     
      setCurrentPage(currentPage + 1);
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  };
 
  const handlePrevious = () => {
    if (currentPage > 0) {
      window.isAllowedNavigation = true;
      setTimeout(() => {
        window.isAllowedNavigation = false;
      }, 100);
     
      setCurrentPage(currentPage - 1);
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  };
 
  const handleSubmitAllReviews = () => {
    if (submitting || isSubmitted) return;
   
    if (!submissionId || !details?.questions?.length) return;
 
    const newErrors: Record<string, string> = {};
 
    details.questions.forEach((q) => {
      if (q.questionType !== QuestionType.MCQ) {
        const scoreValue = scores[q.questionId];
        const feedbackValue = feedbacks[q.questionId];
        const questionData = q as QuestionResponse;
        const maxScore = questionData.maxScore;
 
        if (!scoreValue || scoreValue.trim() === "") {
          newErrors[q.questionId] = "Score is required";
        } else if (isNaN(Number(scoreValue)) || Number(scoreValue) < 0) {
          newErrors[q.questionId] = "Enter a valid score (>= 0)";
        } else if (maxScore && Number(scoreValue) > maxScore) {
          newErrors[q.questionId] = `Score cannot exceed ${maxScore}`;
        }
 
        if (!feedbackValue || feedbackValue.trim() === "") {
          newErrors[q.questionId] = "Feedback is required";
        }
      }
    });
 
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }
 
    setShowSubmitDialog(true);
  };
 
  const handleConfirmSubmit = async () => {
    window.isAllowedNavigation = true;
 
    const reviews = details!.questions.map((q) => ({
      questionId: q.questionId,
      score: q.questionType === QuestionType.MCQ ? getMCQScore(q) : Number(scores[q.questionId] || 0),
      feedback: feedbacks[q.questionId] || "",
    }));
 
    const payload = {
      submissionId,
      status: 3,
      reviews
    };
 
    const apiUrl = import.meta.env.VITE_API_SUBMIT_ALL_REVIEWS;
 
    try {
      setSubmitting(true);
      setShowSubmitDialog(false);
     
      if (!apiUrl) {
        throw new Error("API URL not configured");
      }
 
      if (!reviewerId) {
        throw new Error("Reviewer ID not found");
      }
 
      await axios.post(apiUrl, payload, {
        headers: {
          ReviewerId: reviewerId,
          'Content-Type': 'application/json'
        },
      });
     
      const submittedKey = `submitted_${submissionId}`;
      localStorage.setItem(submittedKey, "true");
     
      const submittedDataKey = `submitted_data_${submissionId}`;
      const submittedData = {
        scores,
        feedbacks,
        submittedAt: new Date().toISOString(),
      };
      localStorage.setItem(submittedDataKey, JSON.stringify(submittedData));
     
      setIsSubmitted(true);
      setHasUnsavedChanges(false);
 
      const draftKey = `draft_${submissionId}`;
      localStorage.removeItem(draftKey);
     
      setTimeout(() => navigate("/review-queue"), 500);
    } catch (err) {
      setSubmitting(false);
      window.isAllowedNavigation = false;
    }
  };
 
  const handleCancelSubmit = () => {
    setShowSubmitDialog(false);
  };
 
  const getOptionBoxClass = (isCorrect: boolean, isUserSelected: boolean) => {
    if (isCorrect) return "option-box option-box-correct";
    if (isUserSelected && !isCorrect) return "option-box option-box-incorrect";
    return "option-box option-box-default";
  };
 
  if (loading)
    return <Typography className="loading-text">Loading details...</Typography>;
  if (error)
    return <Typography className="error-text">Error: {error}</Typography>;
  if (!details || !details.questions?.length)
    return <Typography className="loading-text">No details found.</Typography>;
 
  return (
    <>
      <Box className="page-wrapper">
        <Box className="back-button-container">
          <Button
            variant="outlined"
            onClick={handleBackToQueue}
            className="back-to-queue-button"
          >
            ← Review Queue
          </Button>
        </Box>
       
        <Typography variant="h4" className="title">
          {details.assignmentTitle}
        </Typography>
 
        {!isReviewed && !isPureMCQ && (
          <Typography variant="body2" className="question-count-text">
            Question {currentPage + 1} of {totalPages}
          </Typography>
        )}
 
        {questionsToDisplay.map((q, index) => {
          const questionNumber = isReviewed
            ? index + 1
            : currentPage === 0 && isPureMCQ
              ? index + 1
              : isMixed && currentPage === 0
                ? index + 1
                : currentPage + index + (isMixed ? mcqQuestions.length : 0);
 
          return (
            <Paper key={q.questionId} elevation={0} className="card-wrapper">
              <Typography variant="h6" className="question-title">
                {isReviewed ? `Question ${questionNumber}: ` : ''}{q.questionText}
              </Typography>
 
              {q.questionType === QuestionType.MCQ && (
                <>
                  <Box>
                    {q.options?.map((opt, idx) => {
                      const isUserSelected = opt.isSelected;
                      const isCorrect = opt.isCorrect;
 
                      return (
                        <Box key={idx} className={getOptionBoxClass(isCorrect, isUserSelected)}>
                          <Typography className="option-text">
                            {opt.optionText}
                          </Typography>
                        </Box>
                      );
                    })}
                  </Box>
 
                  <Box className="score-box">
                    <Typography variant="body1" className="score-label">
                      Score: <span className="score-value">{getMCQScore(q)}</span>
                    </Typography>
                  </Box>
                </>
              )}
 
              {(q.questionType === QuestionType.FreeText || q.questionType === QuestionType.GitHubLink) && (
                <>
                  {q.questionType === QuestionType.FreeText && (
                    <Box className="response-box">
                      <Typography variant="body1" className="response-label">
                        Response:
                      </Typography>
                      <Typography variant="body2" className="response-text">
                        {q.responseText || "No response provided."}
                      </Typography>
                    </Box>
                  )}
 
                  {q.questionType === QuestionType.GitHubLink && (
                    <Box className="response-box">
                      <Typography variant="body1" className="response-label">
                        GitHub Link:
                      </Typography>
                      {q.gitHubURL ? (
                        <MuiLink
                          href={q.gitHubURL ?? undefined}
                          target="_blank"
                          rel="noopener noreferrer"
                          underline="hover"
                          className="github-link"
                        >
                          {q.gitHubURL}
                        </MuiLink>
                      ) : (
                        <Typography className="no-link-text">
                          No link provided
                        </Typography>
                      )}
                    </Box>
                  )}
 
                  <Box className="input-fields-container">
                    {(() => {
                      const questionData = q as QuestionResponse;
                      const maxScore = questionData.maxScore;
                     
                      return (
                        <TextField
                          label={`Score${maxScore ? ` (Max: ${maxScore})` : ''}`}
                          type="number"
                          required
                          inputProps={{
                            step: "0.01",
                            min: "0",
                            max: maxScore || undefined
                          }}
                          value={scores[q.questionId] || ""}
                          onChange={(e) =>
                            handleScoreChange(q.questionId, e.target.value)
                          }
                          fullWidth
                          variant="filled"
                          disabled={isSubmitted}
                          className={isSubmitted ? "input-field input-field-disabled" : "input-field"}
                          error={Boolean(
                            errors[q.questionId] === "Score is required" ||
                            errors[q.questionId] === "Enter a valid score (>= 0)" ||
                            errors[q.questionId]?.startsWith("Score cannot exceed")
                          )}
                          helperText={
                            errors[q.questionId] === "Score is required" ||
                            errors[q.questionId] === "Enter a valid score (>= 0)" ||
                            errors[q.questionId]?.startsWith("Score cannot exceed")
                              ? errors[q.questionId]
                              : ""
                          }
                        />
                      );
                    })()}

                    <Box className="feedback-input-container">
                      <TextField
                        label="Feedback"
                        required
                        multiline
                        rows={3}
                        value={feedbacks[q.questionId] || ""}
                        onChange={(e) =>
                          handleFeedbackChange(q.questionId, e.target.value)
                        }
                        fullWidth
                        variant="filled"
                        disabled={isSubmitted}
                        className={isSubmitted ? "input-field input-field-disabled" : "input-field"}
                        error={Boolean(
                          errors[q.questionId] === "Feedback is required" ||
                          feedbackError[q.questionId]
                        )}
                        helperText={
                          errors[q.questionId] === "Feedback is required"
                            ? errors[q.questionId]
                            : feedbackError[q.questionId]
                              ? feedbackError[q.questionId]
                              : ""
                        }
                      />
                      <Button
                        variant="outlined"
                        size="small"
                        onClick={() => handleGenerateAIFeedback(q)}
                        disabled={isSubmitted || generatingFeedback[q.questionId]}
                        className="generate-feedback-button"
                        sx={{
                          marginTop: "8px",
                          textTransform: "none",
                          "&:disabled": {
                            opacity: 0.6,
                          },
                        }}
                      >
                        {generatingFeedback[q.questionId] ? "Generating..." : "Generate AI Feedback"}
                      </Button>
                    </Box>
                  </Box>
                </>
              )}
            </Paper>
          );
        })}
 
        <Box className="navigation-container">
          {!isReviewed && (
            <>
              {!isFirstPage ? (
                <>
                  <Button
                    variant="outlined"
                    onClick={handlePrevious}
                    className="previous-button"
                  >
                    Previous
                  </Button>
                  <Box className="spacer-box" />
                </>
              ) : (
                <Box className="spacer-box" />
              )}
 
              {!isLastPage && (
                <Button
                  variant="contained"
                  color="primary"
                  onClick={handleNext}
                  className="next-button"
                >
                  Next
                </Button>
              )}
 
              {isLastPage && (
                <Button
                  variant="contained"
                  color="primary"
                  onClick={handleSubmitAllReviews}
                  disabled={submitting || isSubmitted}
                  className={
                    submitting || isSubmitted
                      ? "submit-button submit-button-disabled"
                      : "submit-button"
                  }
                >
                  {(submitting || isSubmitted) ? "Submitted" : "Submit All Reviews"}
                </Button>
              )}
            </>
          )}
 
          {isReviewed && <Box className="spacer-box" />}
        </Box>
      </Box>
 
      <Dialog
        open={showExitDialog}
        onClose={(event, reason) => {
          if (reason === 'backdropClick' || reason === 'escapeKeyDown') {
            return;
          }
          handleCancelExit();
        }}
        PaperProps={{
          className: "dialog-paper",
        }}
      >
        <DialogTitle className="dialog-title">
          <Box className="dialog-title-container">
            Do you want to save the draft?
            <IconButton
              aria-label="close"
              onClick={handleCancelExit}
              className="dialog-close-button"
            >
              <CloseIcon />
            </IconButton>
          </Box>
        </DialogTitle>
        <DialogContent>
          <Typography>
            You have unsaved changes. Choose what you'd like to do with your draft.
          </Typography>
        </DialogContent>
        <DialogActions className="dialog-actions">
          <Button
            onClick={handleDiscardAndExit}
            variant="contained"
            className="discard-button"
          >
            Discard Draft
          </Button>
          <Button
            onClick={handleSaveAndExit}
            variant="contained"
            className="save-draft-button"
          >
            Save Draft
          </Button>
        </DialogActions>
      </Dialog>
 
      <Dialog
        open={showSubmitDialog}
        onClose={(event, reason) => {
          if (reason === 'backdropClick' || reason === 'escapeKeyDown') {
            return;
          }
          handleCancelSubmit();
        }}
        PaperProps={{
          className: "dialog-paper",
        }}
      >
        <DialogTitle className="dialog-title">
          <Box className="dialog-title-container">
            Are you sure you want to submit all the reviews?
            <IconButton
              aria-label="close"
              onClick={handleCancelSubmit}
              className="dialog-close-button"
            >
              <CloseIcon />
            </IconButton>
          </Box>
        </DialogTitle>
        <DialogContent>
          <Typography>
            Once submitted, you will be redirected to the Review Queue.
          </Typography>
        </DialogContent>
        <DialogActions className="dialog-actions">
          <Button
            onClick={handleCancelSubmit}
            variant="contained"
            className="discard-button"
          >
            No
          </Button>
          <Button
            onClick={handleConfirmSubmit}
            variant="contained"
            className="save-draft-button"
          >
            Yes
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
};
 
export default SubmissionContent;