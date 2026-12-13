# Code Generation Plan - Module 3b

## Implementation Steps

### Part 1: Privacy Guard (`guard.py`)

- [x] **Step 1.1:** Import `re` module for regex pattern matching
- [x] **Step 1.2:** Define regex pattern for staff IDs: `r'\b[Ee]\d{3}\b'` (word boundary, E or e, exactly 3 digits, word boundary)
- [x] **Step 1.3:** In `refusal_for()`, use `re.findall()` to extract all staff IDs from the text
- [x] **Step 1.4:** Normalize both found IDs and asker_id to uppercase for comparison
- [x] **Step 1.5:** Check if any found ID (after normalization) differs from the asker's ID
- [x] **Step 1.6:** If a different ID is found, return dict with title and reason explaining privacy policy
- [x] **Step 1.7:** If no different IDs found (empty list, or only asker's own ID), return None

### Part 2: Agent Loop (`agent.py`)

- [x] **Step 2.1:** Import required modules: `typing` (TypedDict, Literal), `langgraph.graph` (StateGraph, END), `google.genai.types` (Content, Part), `mcp` (ClientSession)
- [x] **Step 2.2:** Import all helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] **Step 2.3:** Define `AgentState` TypedDict with keys: conversation (list[Content]), tools (list[dict]), ai_calls (int), steps (list[dict]), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list[dict])
- [x] **Step 2.4:** Create `model_step` async function:
  - [x] **Step 2.4a:** Call `await call_model(state["conversation"], state["tools"])`
  - [x] **Step 2.4b:** Increment `state["ai_calls"]` by 1
  - [x] **Step 2.4c:** Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
  - [x] **Step 2.4d:** Add result's tokens to `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`
  - [x] **Step 2.4e:** Append result's `content` to `state["conversation"]`
  - [x] **Step 2.4f:** Return updated state
- [x] **Step 2.5:** Create `tool_step` async function:
  - [x] **Step 2.5a:** Get the last message from conversation (the model's reply with tool_calls)
  - [x] **Step 2.5b:** For each tool call in that message's parts:
    - [x] **Step 2.5b-i:** Time the call with `time.time()`
    - [x] **Step 2.5b-ii:** Call `await call_tool(session, call.name, call.args, asker_id)`, catching exceptions
    - [x] **Step 2.5b-iii:** Calculate elapsed seconds
    - [x] **Step 2.5b-iv:** Append `tool_step(call.name, result_or_error, seconds)` to `state["steps"]`
    - [x] **Step 2.5b-v:** Append `{"name": call.name, "data": result}` to `state["tool_results"]` (skip if error)
    - [x] **Step 2.5b-vi:** Collect (call, result_or_error) tuples for tool_reply
  - [x] **Step 2.5c:** Create tool reply message with `tool_reply(calls_and_results)`
  - [x] **Step 2.5d:** Append tool reply to `state["conversation"]`
  - [x] **Step 2.5e:** Return updated state
- [x] **Step 2.6:** Create `route_after_model` function:
  - [x] **Step 2.6a:** Get last message from conversation
  - [x] **Step 2.6b:** Check if it has function_call parts (tool requests)
  - [x] **Step 2.6c:** Return "tools" if tool_calls exist AND `state["ai_calls"] < MAX_AI_CALLS`, else END
- [x] **Step 2.7:** In `answer()` function, build the graph:
  - [x] **Step 2.7a:** Get tools list with `await list_tools(session)`
  - [x] **Step 2.7b:** Create initial state dict with conversation starting with user's message, empty steps/results, zero counters
  - [x] **Step 2.7c:** Create `StateGraph(AgentState)`
  - [x] **Step 2.7d:** Add node "model" with `model_step`
  - [x] **Step 2.7e:** Add node "tools" with `tool_step`
  - [x] **Step 2.7f:** Set entry point to "model"
  - [x] **Step 2.7g:** Add conditional edge from "model" using `route_after_model`
  - [x] **Step 2.7h:** Add edge from "tools" back to "model"
  - [x] **Step 2.7i:** Compile the graph
- [x] **Step 2.8:** Invoke the graph with initial state and extract final state
- [x] **Step 2.9:** Extract the reply text from the last assistant message in conversation
- [x] **Step 2.10:** Return dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

### Part 3: Testing

- [x] **Step 3.1:** Run `uv run pytest tests/test_module3b.py -v` to verify all tests pass
- [x] **Step 3.2:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] **Step 3.3:** Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 is mentioned
- [x] **Step 3.4:** Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] **Step 3.5:** Run `uv run check.py` to verify all checks pass

## Verification at Each Step

- After Step 1.7: Test guard function in Python REPL or with a simple test script
- After Step 2.10: Run the locked tests to verify agent behavior
- After Step 3.5: Verify all success criteria from the module prompt are met
