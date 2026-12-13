# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` - Privacy Guard Function
**What changes:** Implement `refusal_for(text, asker_id)` function  
**Why:** This enforces the privacy guardrail before any AI interaction  
**How:** Use regex to find staff IDs (E followed by 3 digits, case-insensitive), compare them to asker_id, return refusal dict or None

### 2. `agent.py` - Agent Loop with LangGraph
**What changes:** Implement `answer(session, text, asker_id)` function  
**Why:** This creates the model-tool loop that lets the AI decide which tools to call  
**How:** 
- Define state structure (TypedDict with conversation, tools, ai_calls, steps, tokens, tool_results)
- Create `model_step` node: calls `model_tools.call_model()`, updates conversation and state
- Create `tool_step` node: calls `model_tools.call_tool()` for each requested tool, updates conversation and state
- Create routing function: routes to tool_step if tools requested and ai_calls < 4, else END
- Build StateGraph, compile it, invoke it with initial state
- Return dict with reply, steps, ai_calls, tokens, tool_results

## Tests to Write

No new test files needed - all tests exist in the locked `tests/test_module3b.py`. We will verify our implementation against:
- Guard refusal tests (parametrized for different staff IDs)
- Agent loop tests (tool calling, step ordering, token counting)
- AI call limit test (stops at 4 calls)
- Integration test (two messages through chat route)

## What We Will Not Do

Per the module scope and checklist:
- **Conversation memory**: Each message starts fresh; no history passed to Gemini
- **Questions back to user**: No clarifying questions; agent uses available tools only
- **Allow-list for staff IDs**: No YAML configuration; simple regex pattern matching
- **Modifying given files**: `handler.py`, `mcp_runtime.py`, `model_tools.py` stay unchanged
- **Modifying tests**: `tests/test_module3b.py` is locked

## Order of Implementation

1. **First: `guard.py`** - Simple function with regex, no dependencies, quick to test in isolation
2. **Second: `agent.py`** - More complex, depends on understanding LangGraph, uses model_tools helpers

This order lets us verify the guard works independently before building the agent loop.
