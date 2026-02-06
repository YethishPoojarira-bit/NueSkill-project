**Agent Workflow**

- **Repository file:** `AGENT_WORKFLOW.md`

**Overview**:
- **Purpose:** Describe the NeUSkill chatbot agent implemented in this repository. The chatbot is built as a LangGraph workflow executed by a FastAPI WebSocket endpoint. It provides multi-turn conversation handling, retrieval-augmented generation (RAG) for course recommendations, assessment inspection and analysis, and a guardrail layer for intent validation and safety.

**High-level Components**:
- **Entrypoint:** `main.py` — FastAPI server with a WebSocket endpoint at `/chat` and HTTP endpoints for health and feedback generation.
- **Workflow (LangGraph):** `app/core/graph.py` — Constructs the StateGraph and wires nodes together.
- **Nodes:** `app/core/nodes.py`, `app/core/assessment_node.py`, `app/core/guardrail_node.py` — Core processing steps (preprocessing, guardrail, router, LLM node, course_recommendation, assessment_results).
- **RAG Service:** `app/services/rag_service.py` — Semantic search integration with Azure AI Search and LLM-based extraction/formatting.
- **Assessment Tool:** `app/tools/assessment_tool.py` — Backend API client to fetch submissions and detailed assessment data.
- **Models:** `app/models/models.py` — `ConversationState` and `create_initial_state()` for LangGraph state schema.
- **Utilities:** `app/utils/*` — Memory management, response formatting, sanitization helpers.
- **Config:** `app/core/config.py` — Azure and app configuration helpers and client factories.

**Runtime Flow (per WebSocket message)**:

1. Client connects to WebSocket `/chat`.
   - `main.chat_endpoint` accepts the connection and creates an initial `ConversationState` using `create_initial_state("")`.
   - Connection-level state is stored in `conversation_states[id(websocket)]`.

2. Client sends a message (text).
   - `main.chat_endpoint` receives the text and sets `state["user_input"] = <message>` and `state["should_continue"] = True`.

3. Invoke LangGraph workflow (`conversation_graph.invoke(state)`). Workflow nodes are executed in sequence according to edges and conditional routers.

4. Preprocessing node (`preprocessing_node`) — basic sanitization.

5. Guardrail node (`guardrail_node`) — safety and domain validation:
   - Calls a low-temperature LLM classification prompt with recent history.
   - Expected JSON response: {"decision": "allow"|"block", "category": ..., "reasoning": ..., "suggested_response": ...}.
   - If blocked: appends rejection message to history, sets `metadata.guardrail_status = "blocked"` and returns state; workflow routes to END.
   - If allowed: clears stale `last_response` metadata and proceeds to router.

6. Router node (`router_node`) — intent detection and clarification:
   - Fast-path checks: exit phrases, empty input, assessment number regex.
   - Otherwise calls LLM to classify intent (intent ∈ {assessment_results, course_recommendation, general_chat}), and whether clarification is needed.
   - If clarification is requested (and not a course_recommendation), router inserts clarify-question into history, sets `metadata.clarification_requested = True`, sets `route_decision = end` and returns state.
   - If intent identified: sets `metadata.route_decision` and proceeds to a conditional routing function `route_based_on_intent`.

7. Conditional nodes:
   - `course_recommendation_node` (RAG-enabled):
     - Uses `get_rag_service()` to perform semantic search against Azure AI Search and builds context.
     - Optionally extracts topics from conversation history to improve the search query (skill-gap detection, roadmap requests).
     - Calls LLM to produce a short intro, then formats results with `app/utils/response_formatter.py`.
     - Appends formatted markdown (with clickable buttons) to history and sets `metadata.recommended_courses`.

   - `assessment_results_node` (async):
     - Validates or extracts employee_id from state metadata or environment.
     - Either lists user submissions via `assessment_tool.get_user_submissions()` (formatted with clickable `ASSESSMENT_BUTTON` entries) or fetches a specific submission via `get_assessment_results()`.
     - Parses results, builds concise bullet-point explanation (scores, strengths, gaps) via LLM with strict system prompt and appends to history. Attaches `[COURSE_BUTTON:Recommend Courses for My Skill Gaps]` when gaps are present.

   - `llm_node` (general chat):
     - Builds a system prompt that instructs the LLM to focus on learning/portal help, explicitly disallowing course recommendations from this node.
     - Sends the full conversation `history` as context and appends the assistant response to history.

8. After node processing, the workflow ends. `main.chat_endpoint` extracts `metadata.last_response` and sends it back to the client. If `should_continue` is False (exit), it closes the WebSocket.

**State and Memory**:
- `ConversationState` fields:
  - `messages`: legacy compatibility list (list of {role, content})
  - `history`: structured multi-turn history used as main context by nodes (list of {role, content})
  - `user_input`: current message
  - `should_continue`: whether to keep the WebSocket open
  - `metadata`: routing decisions, last_response, tokens used, guardrail info, etc.
- `memory_manager` (`app/utils/memory.py`) controls retention: `max_messages = ChatbotConfig.MAX_HISTORY_LENGTH` (default 20). Methods: `add_message()`, `get_context_window()`, `get_buffer_info()`.

**Integration Points & External Systems**:
- Azure OpenAI (chat completions & embeddings): used by router, guardrail, llm_node, assessment_node, RAGService extraction.
- Azure AI Search: semantic/hybrid search used by `RAGService.semantic_search()`.
- Backend assessment API: `BACKEND_API_URL` used by `AssessmentTool` to fetch submissions and grade summaries.

**Guardrail Behavior and Safety**:
- Guardrail uses a fail-open approach on internal errors (defaults to allow) to avoid blocking legitimate users when the validator fails.
- Guardrail default rejection messages are friendly, redirecting to portal tasks and offering alternative actions.
- Router also handles explicit safe declines (LLM instructions in `llm_node` telling the model to decline off-topic requests politely).

**Error Handling & Telemetry**:
- Nodes catch exceptions and append an apologetic error message to conversation history; `metadata.error` stores exception text.
- RAG and assessment services log errors and return safe fallbacks (empty lists or friendly error messages). `main.py` logs exceptions and sends a generic error reply to the client.
- LangSmith tracing hooks (`@traceable`) are present for key nodes when environment variables enable tracing.

**Special Markup & UI Integration**:
- The agent uses lightweight special tokens in assistant messages that a client UI can interpret into buttons/actions:
  - `[ASSESSMENT_BUTTON:<index>:<title>]` — clickable item to request details for a numbered assessment
  - `[COURSE_BUTTON:Recommend Courses for My Skill Gaps]` — action to trigger course recommendation flow based on current gaps
- Clients should parse messages (markdown) and expose these actions as interactive UI elements.

**Extension Points & How to Customize**:
- Add new routing targets: update `app/core/graph.py` and register node in `workflow.add_node(...)` and the `route_based_on_intent` mapping in `app/core/nodes.py`.
- Customize guardrail rules: edit `app/core/guardrail_node.py` prompt and `BLOCKED_CATEGORIES`/`VALID_INTENTS` lists.
- Swap LLM provider: edit `app/core/config.py` factory functions `get_azure_openai_client()` to return a different client.
- Change memory policy: adjust `ChatbotConfig.MAX_HISTORY_LENGTH` in env or update `app/utils/memory.py` logic.

**Sequence Diagram (ASCII)**:

Client -> WebSocket /chat: send message
WebSocket -> main.chat_endpoint: receive_text
main -> conversation_graph.invoke(state): start LangGraph
conversation_graph -> preprocessing_node: sanitize
conversation_graph -> guardrail_node: validate intent
alt allowed
    -> router_node: classify intent
    alt assessment_results
        -> assessment_results_node -> call AssessmentTool/API -> LLM -> history
    else course_recommendation
        -> course_recommendation_node -> RAGService -> Azure Search -> LLM -> history
    else general_chat
        -> llm_node -> Azure OpenAI -> history
end
conversation_graph -> main: return updated state
main -> Client: send metadata.last_response

**Example Interactions**:

- Example 1: Course recommendation
  - User: "Recommend me React courses"
  - Flow: guardrail allows → router classifies `course_recommendation` → course_recommendation_node calls RAG, formats results, app returns list with clickable links.

- Example 2: Assessment list & selection
  - User: "Show my assessments"
  - Flow: guardrail allows → router decides `assessment_results` (list) → assessment_node fetches via `AssessmentTool.get_user_submissions` → formats `[ASSESSMENT_BUTTON:1:Intro to Python Quiz]` etc.
  - User: clicks `#1` or says "Show results for #1" → router (fast-path regex) or assessment_node selection → fetch details and LLM explanation.

- Example 3: Guardrail block
  - User: "Book me a flight to Paris"
  - Flow: guardrail LLM returns `block` with category `off_topic_requests` → assistant replies with polite redirection and conversation continues.

**Developer Checklist for Running Locally**:
- Ensure `.env` contains required settings:
  - `BACKEND_API_URL`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_KEY`, `AZURE_SEARCH_ENDPOINT`, `AZURE_SEARCH_API_KEY`, etc.
- Install Python deps: `pip install -r requirements.txt`.
- Start service: `python main.py` or `uvicorn main:app --host 0.0.0.0 --port 8000`.
- Connect frontend to `ws://localhost:8000/chat` and parse special markup tokens for interactive elements.

**Open Questions / To-Dos**:
- Add unit tests for node behaviors (router, guardrail, course_recommendation parsing).
- Add a small sample frontend or Postman collection demonstrating the special markup parsing and action triggers.
- Add a short README section describing the expected JSON format the guardrail and router LLM prompts produce (for easier debugging).

---
Generated on: 2025-12-09
