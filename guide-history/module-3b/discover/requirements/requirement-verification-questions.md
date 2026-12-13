# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking for staff IDs in the guard, should we:

**A)** Match only the exact pattern (E followed by 3 digits: E012, e012) ✓ **Recommended**  
**B)** Also match variations like "E12" or "E0012"  
**C)** Match any mention of "employee 012" or similar phrases  
**D)** Other (please describe)

**Why A:** The tests show examples like E012 and e012. The pattern is simple and unambiguous. The existing `employees.csv` likely uses this format consistently.

[Answer]:
A
---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims with E013's claims"), should we:

**A)** Refuse if ANY staff ID other than the asker's is mentioned ✓ **Recommended**  
**B)** Refuse only if ALL staff IDs are different from the asker's  
**C)** Allow it and let the model handle the privacy logic  
**D)** Other (please describe)

**Why A:** A

[Answer]:
Refuse if ANY staff ID other than the asker's is mentioned
---

## Question 3: LangGraph state structure
For the agent's state graph, should the state dict contain:

**A)** conversation (list of Content), tools (list), ai_calls (int), steps (list), tokens (dict), tool_results (list) ✓ **Recommended**  
**B)** Only conversation and let the nodes track everything else locally  
**C)** A single "context" dict that nodes update freely  
**D)** Other (please describe)

**Why A:** The return value needs ai_calls, tokens, steps, and tool_results. Keeping them in state makes it easy to accumulate values across multiple node executions, and matches what the tests expect.

[Answer]:A
---

## Question 4: When the AI call limit is reached
When the agent hits 4 AI calls without getting a final answer, should we:

**A)** Return empty reply ("") with all the steps collected so far ✓ **Recommended**  
**B)** Return a fallback message like "I need more information"  
**C)** Return the last thing the model said, even if incomplete  
**D)** Other (please describe)

**Why A:** The test checks `result["reply"] == ""` is acceptable when stopping at the limit. Handler.py already has fallback logic (FINANCE_TEAM_REPLY) for empty replies.

[Answer]:
A
---

## Question 5: Tool call error handling
If a tool call fails (e.g., MCP server error), should we:

**A)** Pass the error back to the model in tool_reply() so it can try another approach ✓ **Recommended**  
**B)** Stop immediately and return the error to the user  
**C)** Retry the same tool call automatically  
**D)** Other (please describe)

**Why A:** `model_tools.tool_reply()` already handles errors - it creates a function_response with the error. The model can see the failure and potentially try a different tool or answer differently.

[Answer]:
A
---

## Question 6: LangGraph routing edge logic
The routing edge after the model step should:

**A)** Go to tool step if tool_calls exist AND ai_calls < MAX_AI_CALLS, else END ✓ **Recommended**  
**B)** Go to tool step if tool_calls exist (no ai_calls check), else END  
**C)** Always go to tool step, which decides whether to call tools or end  
**D)** Other (please describe)

**Why A:** The requirement is "stops after 4 AI calls." The edge is the natural place to enforce this limit, and the tests confirm this behavior.

[Answer]:
A
---

## Assumptions

Based on the module prompt, tests, and existing code, I'm assuming:

1. **Staff ID format**: Staff IDs follow the pattern of one letter 'E' followed by exactly 3 digits (E012), case-insensitive
2. **Conversation starts fresh**: The conversation starts with the user's message; no memory from previous messages (Module 3 scope)
3. **State changes in nodes only**: LangGraph's constraint that edges cannot modify state means all accumulation (steps, tokens, tool_results) happens in the model_step and tool_step nodes
4. **Tool results structure**: Each tool result is stored as `{"name": tool_name, "data": result_data}` for handler.py to use in citations
5. **Empty reply handling**: An empty reply string is acceptable when the limit is hit; handler.py converts it to FINANCE_TEAM_REPLY
6. **Synchronous execution**: Even though the agent function is async, LangGraph will handle the execution flow; we just define nodes and edges

Please review and provide answers to any questions where you'd like a different approach than the recommended option.
