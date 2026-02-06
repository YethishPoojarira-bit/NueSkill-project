import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import ReactMarkdown from "react-markdown";
import { useSelector } from "react-redux";
import { RootState } from "../../redux/store";
import "./Chatbot.css";
import SparkleBackground from "./SparkleBackground";

const BOT_AVATAR = "🤖";
const USER_AVATAR = "🧑";

const initialMessages = [
  {
    id: 1,
    sender: "bot",
    text: "Hello! How can I assist you with your learning today?",
  },
];

const Chatbot = () => {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState(initialMessages);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const [connectionStatus, setConnectionStatus] = useState<
    "disconnected" | "connecting" | "connected"
  >("disconnected");

  // Get authenticated user's employee ID from Redux
  const userId = useSelector((state: RootState) => state.auth.user?.employeeId);

  // Handle assessment button clicks
  const handleAssessmentClick = (assessmentNumber: string) => {
    const message = `Show results for #${assessmentNumber}`;
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      return;
    }
    setSending(true);
    setMessages((msgs) => [
      ...msgs,
      { id: Date.now(), sender: "user", text: message },
    ]);
    wsRef.current.send(message);
  };

  // Handle course recommendation button clicks
  const handleCourseButtonClick = (buttonText: string) => {
    const message = "suggest me courses based on my weakness";
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      return;
    }
    setSending(true);
    setMessages((msgs) => [
      ...msgs,
      { id: Date.now(), sender: "user", text: buttonText },
    ]);
    wsRef.current.send(message);
  };

  // Render bot message with clickable assessment and course buttons
  const renderBotMessage = (text: string) => {
    const parts: React.ReactNode[] = [];
    let lastIndex = 0;

    // Combine patterns for assessment and course buttons
    const combinedRegex = /\[(ASSESSMENT_BUTTON|COURSE_BUTTON):([^\]]+)\]/g;
    let match;

    while ((match = combinedRegex.exec(text)) !== null) {
      // Add text before button
      if (match.index > lastIndex) {
        parts.push(
          <ReactMarkdown key={`text-${lastIndex}`}>
            {text.substring(lastIndex, match.index)}
          </ReactMarkdown>
        );
      }

      const buttonType = match[1];
      const buttonData = match[2];

      if (buttonType === "ASSESSMENT_BUTTON") {
        // Parse assessment button: "number:title"
        const [assessmentNumber, ...titleParts] = buttonData.split(":");
        const assessmentTitle = titleParts.join(":");
        parts.push(
          <button
            key={`btn-assessment-${assessmentNumber}-${match.index}`}
            className="assessment-button"
            onClick={() => handleAssessmentClick(assessmentNumber)}
            disabled={sending}
          >
            {assessmentNumber}. {assessmentTitle}
          </button>
        );
      } else if (buttonType === "COURSE_BUTTON") {
        // Course recommendation button
        parts.push(
          <button
            key={`btn-course-${match.index}`}
            className="course-recommendation-button"
            onClick={() => handleCourseButtonClick(buttonData)}
            disabled={sending}
          >
            <span>📚 {buttonData}</span>
          </button>
        );
      }

      lastIndex = combinedRegex.lastIndex;
    }

    // Add remaining text
    if (lastIndex < text.length) {
      parts.push(
        <ReactMarkdown
          key={`text-${lastIndex}`}
          components={{
            a: ({ node, ...props }) => (
              <a {...props} target="_blank" rel="noopener noreferrer" />
            ),
          }}
        >
          {text.substring(lastIndex)}
        </ReactMarkdown>
      );
    }

    return parts.length > 0 ? (
      <>{parts}</>
    ) : (
      <ReactMarkdown
        components={{
          a: ({ node, ...props }) => (
            <a {...props} target="_blank" rel="noopener noreferrer" />
          ),
        }}
      >
        {text}
      </ReactMarkdown>
    );
  };

  // WebSocket connection management
  useEffect(() => {
    if (open && !wsRef.current) {
      setConnectionStatus("connecting");

      // Build WebSocket URL with employee_id parameter for assessment feature
      const baseWsUrl = import.meta.env.VITE_CHATBOT_WS_URL;
      const wsUrl = userId ? `${baseWsUrl}?employee_id=${userId}` : baseWsUrl;

      console.log("🔗 Connecting to chatbot:", wsUrl);
      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log("✅ Connected to chatbot service");
        setConnectionStatus("connected");
      };

      ws.onmessage = (event) => {
        const botReply = event.data;
        setMessages((msgs) => [
          ...msgs,
          { id: Date.now(), sender: "bot", text: botReply },
        ]);
        setSending(false);
      };

      ws.onerror = (error) => {
        console.error("❌ WebSocket error:", error);
        setMessages((msgs) => [
          ...msgs,
          {
            id: Date.now(),
            sender: "bot",
            text: "Sorry, I'm having trouble connecting. Please make sure the backend is running.",
          },
        ]);
        setSending(false);
        setConnectionStatus("disconnected");
      };

      ws.onclose = () => {
        console.log("🔌 Disconnected from chatbot service");
        wsRef.current = null;
        setConnectionStatus("disconnected");
      };

      wsRef.current = ws;
    }

    // Cleanup on unmount or close
    return () => {
      if (!open && wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [open, userId]);

  useEffect(() => {
    if (open && messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, open]);

  const handleSend = () => {
    if (!input.trim() || sending) return;

    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      setMessages((msgs) => [
        ...msgs,
        {
          id: Date.now(),
          sender: "bot",
          text: "Connection lost. Please close and reopen the chat.",
        },
      ]);
      return;
    }

    setSending(true);

    // Add user message to UI
    setMessages((msgs) => [
      ...msgs,
      { id: Date.now(), sender: "user", text: input },
    ]);

    // Send message through WebSocket
    wsRef.current.send(input);
    setInput("");
  };

  return (
    <>
      <motion.button
        className="chatbot-fab"
        initial={{ opacity: 0, scale: 0, rotate: -180 }}
        animate={{
          opacity: 1,
          scale: 1,
          rotate: 0,
        }}
        transition={{ type: "spring", stiffness: 300, damping: 20 }}
        whileHover={{
          scale: 0.3,
          rotate: [0, -10, 10, -10, 0],
          transition: { duration: 0.5 },
        }}
        whileTap={{ scale: 0.9 }}
        onClick={() => setOpen(!open)}
        aria-label={open ? "Close chatbot" : "Open chatbot"}
      >
        <img
          src="src\assets\chatBot-modified.png"
          alt="Chatbot"
          className="chatbot-fab-icon"
        />
      </motion.button>
      <AnimatePresence>
        {open && (
          <motion.div
            className="chatbot-popup"
            initial={{ opacity: 0, y: -50, scale: 0.8, rotateX: 20 }}
            animate={{
              opacity: 1,
              y: 0,
              scale: 1,
              rotateX: 0,
              transition: {
                type: "spring",
                stiffness: 300,
                damping: 25,
                staggerChildren: 0.1,
              },
            }}
            exit={{
              opacity: 0,
              y: -50,
              scale: 0.8,
              rotateX: 20,
              transition: { duration: 0.3 },
            }}
          >
            <SparkleBackground />
            <div className="chatbot-header">
              <div className="chatbot-header-left">
                <span className="chatbot-title">Learning Assistant Bot</span>
                <span
                  className={`connection-status connection-status-${connectionStatus}`}
                >
                  <span className="status-indicator"></span>
                  {connectionStatus === "connected" && "Connected"}
                  {connectionStatus === "connecting" && "Connecting..."}
                  {connectionStatus === "disconnected" && "Disconnected"}
                </span>
              </div>
              <button
                className="chatbot-close"
                onClick={() => setOpen(false)}
                aria-label="Close chatbot"
              >
                ✕
              </button>
            </div>
            <div className="chatbot-messages">
              {messages.map((msg, index) => (
                <motion.div
                  key={msg.id}
                  className={`chatbot-message chatbot-message-${msg.sender}`}
                  initial={{
                    opacity: 0,
                    x: msg.sender === "user" ? 60 : -60,
                    y: 20,
                    scale: 0.8,
                    rotateZ: msg.sender === "user" ? 5 : -5,
                  }}
                  animate={{
                    opacity: 1,
                    x: 0,
                    y: 0,
                    scale: 1,
                    rotateZ: 0,
                  }}
                  transition={{
                    type: "spring",
                    stiffness: 400,
                    damping: 25,
                    delay: index * 0.05,
                  }}
                >
                  <span className="chatbot-avatar">
                    {msg.sender === "user" ? USER_AVATAR : BOT_AVATAR}
                  </span>
                  <span className="chatbot-bubble">
                    {msg.sender === "bot"
                      ? renderBotMessage(msg.text)
                      : msg.text}
                  </span>
                </motion.div>
              ))}
              <div ref={messagesEndRef} />
            </div>
            <div className="chatbot-input-row">
              <input
                className="chatbot-input"
                type="text"
                placeholder="Type your message..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && !sending && handleSend()}
                disabled={sending}
                maxLength={150}
              />
              <motion.button
                className="chatbot-send"
                onClick={handleSend}
                disabled={sending || !input.trim()}
                whileTap={{ scale: 0.9 }}
                aria-label="Send message"
              >
                {sending ? (
                  <span className="chatbot-spinner" />
                ) : (
                  <img
                    src="https://creazilla-store.fra1.digitaloceanspaces.com/icons/3507350/send-icon-icon-md.png"
                    alt="Send"
                    className="chatbot-send-icon"
                  />
                )}
              </motion.button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};

export default Chatbot;
