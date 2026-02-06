import React, { useState } from "react";
import { useNavigate, useLocation, Link } from "react-router-dom";
import { signInWithEmailAndPassword } from "firebase/auth";
import { auth } from "../../services/firebase";
import { useDispatch } from "react-redux";
import { loginSuccess } from "../../redux/slice/authSlice";
import axios from "axios";
import logo from "../../assets/logo.png";
import background from "../../assets/background.jpg";
import "../../App.css";
import "./Login.css";

const Login: React.FC = () => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useDispatch();
  const from = (location.state as any)?.from?.pathname || "/dashboard";



  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (!email || !password) {
      setError("Please enter both email and password.");
      return;
    }

    setLoading(true);
    try {
      const userCred = await signInWithEmailAndPassword(auth, email, password);
      const token = await userCred.user.getIdToken();

      const apiBaseUrl = import.meta.env.VITE_AUTH_API_BASE_URL?.replace(/\/$/, "");
      if (!apiBaseUrl) {
        throw new Error("VITE_AUTH_API_BASE_URL is not defined in .env");
      }

      const loginUrl = `${apiBaseUrl}/login`;
      const response = await axios.post(loginUrl, { token });
      const data = response.data;

      if (!data || !data.employeeId) {
        throw new Error("Invalid response from authentication API");
      }

      dispatch(
        loginSuccess({
          user: {
            employeeId: data.employeeId,
            uid: data.firebaseUid,
            email: data.email,
            name: data.name,
            role: data.role,
            firstName: data.name?.split(" ")[0] || "",
            lastName: data.name?.split(" ")[1] || "",
          },
          token,
        })
      );

      const userRole = data.role?.toLowerCase();

      if (userRole === "practice lead" || userRole === "practicelead") {
        navigate("/practice-lead-dashboard", { replace: true });
      } else {
        navigate(from, { replace: true });
      }
    } catch (err: any) {
      console.error("Login error:", err);
      const errorMessage =
        err.response?.data?.message ||
        err.response?.data?.error ||
        err.message ||
        "Login failed. Please try again.";
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="login-cover"
      style={{ backgroundImage: `url(${background})` }}
    >
      <div className="login-box">
        <img src={logo} alt="Neudesic Logo" className="login-logo" />
        <h2 className="login-title">Sign In</h2>
        {error && <p className="login-error">{error}</p>}
        <form onSubmit={handleLogin}>
          <input
            type="email"
            placeholder="Enter your Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className="login-input"
          />
          <input
            type="password"
            placeholder="Enter your Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            className="login-input"
          />
          <button
            type="submit"
            disabled={loading}
            className={`login-button ${loading ? "disabled" : ""}`}
          >
            {loading ? "Signing in..." : "Login"}
          </button>
        </form>
        <p className="login-footer">
          Don't have an account?{" "}
          <Link to="/signup" className="login-link">
            Sign Up
          </Link>
        </p>
        <p className="login-privacy">
          Read our{" "}
          <a
            href="https://neudesic.com/privacy-policy"
            target="_blank"
            rel="noopener noreferrer"
            className="login-privacy-link"
          >
            Privacy Policy
          </a>
        </p>
      </div>
    </div>
  );
};

export default Login;
