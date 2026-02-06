# Chatbot Backend - LangGraph-Powered Azure OpenAI Service

A Python FastAPI WebSocket server that integrates with Azure OpenAI using **LangGraph** for stateful, graph-based conversation management. Powers the chatbot in the Online Learning Portal's React frontend.

## 🎯 Features

- **LangGraph Workflow**: State-based conversation management with graph nodes
- **Real-time WebSocket Communication**: Instant bidirectional chat between frontend and Azure OpenAI
- **Modular Architecture**: Separation of concerns with dedicated files for models, nodes, graph, and config
- **Router Node**: Intelligent routing for conversation flow control
- **LLM Node**: Azure OpenAI integration for response generation
- **Conversation History**: Maintains context throughout the conversation
- **CORS Enabled**: Ready for React frontend integration
- **Error Handling**: Graceful error handling and comprehensive logging
- **Health Checks**: Built-in health check endpoint
- **Environment Variables**: Secure configuration management

## 📋 Prerequisites

- Python 3.8 or higher
- Azure OpenAI API credentials
- Node.js (for running the React frontend)

## 🏗️ Architecture

The chatbot backend follows a modular, graph-based architecture:

```
chatbot_backend/
├── chat_service.py          # FastAPI WebSocket server (main entry point)
├── config.py                # Azure OpenAI and app configuration
├── models.py                # LangGraph state schema definitions
├── nodes.py                 # Graph nodes (router, LLM, preprocessing)
├── graph.py                 # LangGraph workflow builder
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # Documentation
```

### Workflow Flow:

```
User Message → Preprocessing Node → Router Node → LLM Node → Response
                                         ↓
                                      END (if exit)
```

## 🚀 Installation

1. **Navigate to the chatbot_backend directory:**

   ```bash
   cd chatbot_backend
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**

   Create a `.env` file based on `.env.example`:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your Azure OpenAI credentials:

   ```env
   AZURE_OPENAI_ENDPOINT=https://your-endpoint.cognitiveservices.azure.com/
   AZURE_OPENAI_API_KEY=your-api-key-here
   AZURE_OPENAI_API_VERSION=2024-08-01-preview
   AZURE_OPENAI_MODEL=gpt-4.1
   ```

## ▶️ Running the Service

Start the chatbot service:

```bash
python chat_service.py
```

You should see:

```
INFO:__main__:============================================================
INFO:__main__:🚀 Starting Chatbot Service with LangGraph
INFO:__main__:============================================================
INFO:__main__:📍 Server: http://0.0.0.0:8000
INFO:__main__:🔌 WebSocket: ws://localhost:8000/chat
INFO:__main__:🏥 Health Check: http://localhost:8000/health
INFO:__main__:============================================================
INFO:graph:Conversation graph compiled successfully
```

## 🔗 Integration with React Frontend

### WebSocket Connection URL:

```
ws://localhost:8000/chat
```

### Updating the Chatbot Component

Update `online_learning_ui/src/components/Chatbot/Chatbot.tsx` to connect to the WebSocket server:

```typescript
import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import "./Chatbot.css";
import SparkleBackground from "./SparkleBackground";

const BOT_AVATAR = "🤖";
const USER_AVATAR = "🧑";

const initialMessages = [
  {
    id: 1,
    sender: "bot",
    text: "Hi! I'm your magical assistant. How can I help you today?",
  },
];

const Chatbot = () => {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState(initialMessages);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);

  // Connect to WebSocket when chatbot opens
  useEffect(() => {
    if (open && !wsRef.current) {
      const ws = new WebSocket('ws://localhost:8000/chat');

      ws.onopen = () => {
        console.log('✅ Connected to chatbot service');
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
        console.error('❌ WebSocket error:', error);
        setMessages((msgs) => [
          ...msgs,
          { id: Date.now(), sender: "bot", text: "Sorry, I'm having trouble connecting. Please try again later." },
        ]);
        setSending(false);
      };

      ws.onclose = () => {
        console.log('🔌 Disconnected from chatbot service');
        wsRef.current = null;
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
  }, [open]);

  useEffect(() => {
    if (open && messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, open]);

  const handleSend = () => {
    if (!input.trim() || sending || !wsRef.current) return;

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
          scale: 1.15,
          rotate: [0, -10, 10, -10, 0],
          transition: { duration: 0.5 },
        }}
        whileTap={{ scale: 0.9 }}
        onClick={() => setOpen(!open)}
        aria-label={open ? "Close chatbot" : "Open chatbot"}
      >
        <img
          src="src\\assets\\chatBot-modified.png"
          alt="Chatbot"
          className="chatbot-fab-icon"
          style={{ width: "50px", height: "50px", objectFit: "contain" }}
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
              <span className="chatbot-title">Magical Chatbot</span>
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
                  className={\`chatbot-message chatbot-message-\${msg.sender}\`}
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
                  whileHover={{
                    scale: 1.03,
                    y: -2,
                    transition: { duration: 0.2 },
                  }}
                >
                  <span className="chatbot-avatar">
                    {msg.sender === "user" ? USER_AVATAR : BOT_AVATAR}
                  </span>
                  <span className="chatbot-bubble">{msg.text}</span>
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
                    width="28"
                    height="28"
                    style={{ objectFit: "contain" }}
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
```

## 🧪 Testing the Integration

1. **Start the Python backend:**

   ```bash
   cd chatbot_backend
   python chat_service.py
   ```

2. **Start the React frontend:**

   ```bash
   cd online_learning_ui
   npm run dev
   ```

3. **Open the application** in your browser and click the chatbot icon to test!

## 📡 API Endpoints

| Endpoint  | Type      | Description                  |
| --------- | --------- | ---------------------------- |
| `/`       | GET       | Service status and info      |
| `/health` | GET       | Health check endpoint        |
| `/chat`   | WebSocket | Main chat WebSocket endpoint |

## 🔍 How It Works

### LangGraph Workflow

1. **User Input** → WebSocket receives message from frontend
2. **Preprocessing Node** → Sanitizes and validates user input
3. **Router Node** → Determines routing:
   - Check for exit phrases (bye, quit, etc.)
   - Validate input
   - Route to LLM or END
4. **LLM Node** → If routed to continue:
   - Adds user message to conversation history
   - Calls Azure OpenAI with full context
   - Appends assistant response to history
   - Returns updated state
5. **Response** → Bot reply sent back through WebSocket
6. **State Management** → Conversation state persisted per connection

### Conversation Flow:

```
User Message
    ↓
[Preprocessing Node]
    ↓
[Router Node]
    ↓
  Should Continue? → No → END
    ↓ Yes
[LLM Node]
    ↓
Azure OpenAI
    ↓
Bot Response → Frontend
```

### Key Components:

- **models.py**: Defines `ConversationState` TypedDict with messages, metadata, and flags
- **nodes.py**: Contains processing logic for each graph node
- **graph.py**: Builds and compiles the LangGraph workflow
- **config.py**: Manages Azure OpenAI client and configuration
- **chat_service.py**: FastAPI server with WebSocket endpoint

## 🐛 Troubleshooting

### Backend Issues:

- **Connection refused**: Ensure Python service is running on port 8000
- **API errors**: Verify Azure OpenAI API key and endpoint are correct
- **Module not found**: Run `pip install -r requirements.txt`

### Frontend Issues:

- **WebSocket connection failed**: Check if backend is running (`http://localhost:8000/health`)
- **CORS errors**: Backend has CORS enabled for all origins
- **Not receiving responses**: Check browser console for WebSocket errors

## 📝 Console Output

When running, you'll see detailed logs:

```
INFO:__main__:✅ WebSocket connection established [ID: 140234567890]
INFO:__main__:👤 User [140234567890]: Hello!
INFO:nodes:Router: Routing to LLM node
INFO:nodes:LLM Node: Processing message with 2 messages in history
INFO:nodes:LLM Node: Generated response (156 tokens)
INFO:__main__:🤖 Bot [140234567890]: Hi! How can I assist you today?
INFO:__main__:🔌 WebSocket connection closed [ID: 140234567890]
INFO:__main__:Cleaned up state for connection 140234567890
```

## 🧩 Extending the Chatbot

### Adding Custom Nodes

Create a new node in `nodes.py`:

```python
def custom_node(state: ConversationState) -> ConversationState:
    """Your custom processing logic."""
    # Process state
    state["metadata"]["custom_field"] = "value"
    return state
```

Add it to the graph in `graph.py`:

```python
workflow.add_node("custom", custom_node)
workflow.add_edge("preprocessing", "custom")
workflow.add_edge("custom", "router")
```

### Adding New Routes

Modify the `router_node` in `nodes.py` to add conditional routing:

```python
def router_node(state: ConversationState) -> ConversationState:
    user_input = state.get("user_input", "").lower()

    # Custom routing logic
    if "help" in user_input:
        state["metadata"]["route_to"] = "help_node"
    elif "feedback" in user_input:
        state["metadata"]["route_to"] = "feedback_node"
    else:
        state["metadata"]["route_to"] = "llm_node"

    return state
```

## 🔐 Security Notes

⚠️ **For Production:**

- Replace `allow_origins=["*"]` with your specific frontend URL
- Use environment variables for API keys
- Implement authentication and rate limiting
- Use HTTPS/WSS protocols

## 📚 Technologies Used

- **LangGraph**: State-based graph workflow orchestration
- **LangChain**: LLM application framework
- **FastAPI**: Modern Python web framework
- **Uvicorn**: ASGI server
- **Azure OpenAI**: GPT-4.1 model
- **WebSockets**: Real-time communication
- **Python-dotenv**: Environment variable management
- **Pydantic**: Data validation
- **React**: Frontend framework (existing)

## 📖 Additional Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Documentation](https://python.langchain.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Azure OpenAI Documentation](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
