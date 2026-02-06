import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import {
  createUserWithEmailAndPassword,
  updateProfile,
  onAuthStateChanged,
  signOut,
  setPersistence,
  inMemoryPersistence,
} from "firebase/auth";
import { auth } from "../../services/firebase";
import axios from "axios";
import logo from "../../assets/logo.png";
import background from "../../assets/background.jpg";
import "./Signup.css"; 

const Signup: React.FC = () => {
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [passwordErrors, setPasswordErrors] = useState<string[]>([]);
  const navigate = useNavigate();

  const validatePassword = (pwd: string): string[] => {
    const errors: string[] = [];
    if (pwd.length < 8) errors.push("At least 8 characters");
    if (!/[A-Z]/.test(pwd)) errors.push("At least one uppercase letter");
    if (!/[!@#$%^&*(),.?":{}|<>]/.test(pwd)) errors.push("At least one special character");
    return errors;
  };

  const handlePasswordChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newPassword = e.target.value;
    setPassword(newPassword);
    setPasswordErrors(validatePassword(newPassword));
  };


  const handleSignup = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setSuccess("");

    if (passwordErrors.length > 0) {
      setError("Please fix password requirements before signing up.");
      setLoading(false);
      return;
    }

    try {
      await setPersistence(auth, inMemoryPersistence);

      const userCred = await createUserWithEmailAndPassword(auth, email, password);
      await updateProfile(userCred.user, { displayName: `${firstName} ${lastName}` });

      const token = await userCred.user.getIdToken();
      await axios.post(import.meta.env.VITE_AUTH_API_REGISTER_URL, {
        token,
        firstName,
        lastName,
        email,
      });

      setSuccess("Account created successfully! Redirecting to login");

      await signOut(auth);

      onAuthStateChanged(auth, (user) => {
        if (!user) {
          setTimeout(() => navigate("/login", { replace: true }), 500);
        }
      });
    } catch (err: any) {
      console.error("Signup error:", err);
      if (err.code === "auth/email-already-in-use") {
        setError("This email is already registered. Please login instead.");
      } else if (err.code === "auth/weak-password") {
        setError("Password should be at least 6 characters long.");
      } else if (err.response?.status === 400) {
        setError("Account already exists on our system.");
      } else {
        setError("Signup failed. Please try again later.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="signup-cover"
      style={{ backgroundImage: `url(${background})` }}
    >
      <div className="signup-box">
        <img src={logo} alt="Neuskill Logo" className="signup-logo" />
        <h2 className="signup-title">Create Account</h2>

        {error && <p className="signup-error">{error}</p>}
        {success && <p className="signup-success">{success}</p>}

        <form onSubmit={handleSignup}>
          <input
            type="text"
            placeholder="First Name"
            value={firstName}
            onChange={(e) => setFirstName(e.target.value)}
            required
            className="signup-input"
          />
          <input
            type="text"
            placeholder="Last Name"
            value={lastName}
            onChange={(e) => setLastName(e.target.value)}
            required
            className="signup-input"
          />
          <input
            type="email"
            placeholder="Enter your Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className="signup-input"
          />
          <input
            type="password"
            placeholder="Create a password"
            value={password}
            onChange={handlePasswordChange}
            required
            className="signup-input"
          />

          {password && passwordErrors.length > 0 && (
            <div className="password-requirements">
              <p className="password-requirements-title">Password must have:</p>
              {passwordErrors.map((err, idx) => (
                <p key={idx} className="password-error">• {err}</p>
              ))}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className={`signup-button ${loading ? "disabled" : ""}`}
          >
            {loading ? "Creating Account..." : "Sign Up"}
          </button>
        </form>

        <p className="signup-footer">
          Already have an account?{" "}
          <Link to="/login" className="signup-link">
            Login
          </Link>
        </p>
      </div>
    </div>
  );
};

export default Signup;
