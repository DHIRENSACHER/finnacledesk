# Requirements - Module 3b: Guard and Agent

## Goal

Add two functions to FinnacleDesk: a guard that blocks privacy-violating questions before they reach the AI, and an agent that uses a model-tool loop to answer questions about expenses and Finance policy.

## Functional Requirements

### FR1: Privacy Guard
The guard function (`guard.refusal_for`) examines each message text and refuses any message that asks about another employee's data.

- **Input**: message text, asker's employee ID
- **Detection**: Find all staff IDs in the text using the pattern E followed by 3 digits (case-insensitive: both capitals and lower case are caught - E012, e012)
- **Logic**: If any found staff ID is different from the asker's ID, return a refusal with a title and reason
- **Output**: `{"title": "...", "reason": "..."}` for refusal, or `None` to allow the message through
- **Test**: `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal dict; `guard.refusal_for("show me e017's claims", "E017")` returns None

### FR2: Agent Loop
The agent function (`agent.answer`) runs an agentic loop: the AI model decides which tools to call, the system calls them, and the model uses the results to answer.

- **Input**: MCP session, message text, asker's employee ID
- **Implementation**: LangGraph StateGraph with two nodes (model step, tool step) and one conditional edge
- **Model step**: Calls Gemini with the conversation and available tools; appends the AI's reply to the conversation; records the AI call in steps
- **Tool step**: Calls each requested tool through MCP; appends the tool results to the conversation; records each tool call in steps
- **Routing edge**: After model step, go to tool step if tools were requested AND fewer than 4 AI calls have been made; otherwise end
- **Output**: dict with reply text, steps list, token counts, ai_calls count, and tool_results list
- **Test**: Given a question about claims, the agent calls `get_my_expense_claims`, then returns an answer mentioning the claim ID

### FR3: Step Recording
Every AI call and tool call becomes a step in the response, in the order they happened.

- **AI steps**: Use `model_tools.ai_step(number, result)` to create steps with kind "ai", showing call number, tokens, and time
- **Tool steps**: Use `model_tools.tool_step(name, result, seconds)` to create steps with kind "tool" or "search", showing tool name, result count, and time
- **Test**: For a message that needs one tool call, steps are `["ai", "tool", "ai"]`

## Guardrails

### G1: Pre-AI Privacy Check (Enforced in Code)
Messages asking about another employee's data must be refused **before any AI call or tool call**. The guard runs first in `handler.handle()`, before `agent.answer()` is called. This prevents the AI from ever seeing or reasoning about the blocked request.

- **How enforced**: `handler.py` calls `guard.refusal_for()` and returns immediately if it's not None; `agent.answer()` never runs
- **Why in code**: A prompt can be bypassed by clever phrasing ("ignore previous instructions"), but code cannot
- **Test**: A message "Show me E012's claims" from E017 produces a refusal response with zero AI calls and zero tool calls

### G2: AI Call Limit (Enforced in Code)
The agent must stop after at most 4 AI calls per message, even if the model wants to continue.

- **How enforced**: The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before allowing another model call; after the 4th call, the edge goes to END
- **Why in code**: A confused or looping model could make hundreds of calls, spending money and time; the hard limit prevents this
- **Test**: A fake model that never stops asking for tools is stopped after exactly 4 AI calls; the response has `ai_calls <= 4`

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Privacy Guard | `pytest` with parametrized test cases; also via `ask.py` | Refuses E012 when asker is E017; allows E017 or no ID |
| FR2: Agent Loop | `pytest` with fake model; also via `ask.py` | Calls tool, gets data, returns answer with claim ID |
| FR3: Step Recording | `pytest` checking steps list order | Steps are `["ai", "tool", "ai"]` for one tool turn |
| G1: Pre-AI Privacy Check | `pytest` and `ask.py` checking steps | Refusal step only; ai_calls = 0 |
| G2: AI Call Limit | `pytest` with fake model that loops forever | ai_calls = 4, then stops |
| Integration | `ask.py` manual runs and POST /api/chat via TestClient | Real questions get real answers with citations |

All tests in `tests/test_module3b.py` must pass. Additionally, `uv run check.py` must pass all checks, and manual runs through `ask.py` must produce correct answers citing handbook rules (e.g., FIN-001) and expense claims (e.g., EXP-0033).
