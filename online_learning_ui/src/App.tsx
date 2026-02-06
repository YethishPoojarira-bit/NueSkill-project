import React, { useEffect, useState } from "react";
import { BrowserRouter as Router } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import axios from "axios";
import { onAuthStateChanged } from "firebase/auth";
import { auth } from "./services/firebase";
import { loginSuccess, logout } from "./redux/slice/authSlice";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import AppRoutes from "./routes/AppRoutes";
import type { RootState } from "./redux/store";
import "./App.css";

import Chatbot from "./components/Chatbot/Chatbot";

const queryClient = new QueryClient();

function App() {
  const dispatch = useDispatch();
  const [loading, setLoading] = useState(true);
  const { user } = useSelector((state: RootState) => state.auth);

  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, async (currentUser) => {
      if (currentUser) {
        try {
          const tokenResult = await currentUser.getIdTokenResult(true);
          const token = tokenResult.token;

          const response = await axios.post(
            import.meta.env.VITE_AUTH_API_VALIDATE_URL,
            { token },
            { headers: { "Content-Type": "application/json" } }
          );

          const employee = response.data;

          dispatch(
            loginSuccess({
              user: {
                uid: currentUser.uid,
                email: currentUser.email || "",
                name: employee.name || "",
                firstName: employee.name?.split(" ")[0] || "",
                lastName: employee.name?.split(" ")[1] || "",
                employeeId: employee.employeeId,
                role: employee.role?.toLowerCase() || "consultant",
              },
              token,
            })
          );
        } catch (error) {
          console.error("Token validation failed:", error);
          dispatch(logout());
        }
      } else {
        dispatch(logout());
      }

      setLoading(false);
    });

    return () => unsubscribe();
  }, [dispatch]);

  if (loading) {
    return (
      <div className="loading-screen">
        <h3>Checking session...</h3>
      </div>
    );
  }

  // Check if chatbot should be visible (only for consultant and sme roles)
  const shouldShowChatbot =
    user &&
    (user.role?.toLowerCase() === "consultant" ||
      user.role?.toLowerCase() === "sme");

  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <AppRoutes />
        {shouldShowChatbot && <Chatbot />}
      </Router>
    </QueryClientProvider>
  );
}

export default App;
