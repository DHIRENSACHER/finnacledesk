"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict, Literal

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    tools: list[dict]
    ai_calls: int
    steps: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    session: ClientSession  # MCP session for tool calls
    asker_id: str  # Employee ID for tool calls


async def model_step(state: AgentState) -> AgentState:
    """Call the model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Record the AI step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate tokens
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Append the model's reply to conversation
    state["conversation"].append(result["content"])
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call the requested tools and add their results to the conversation."""
    # Get the last message (the model's reply with tool calls)
    last_message = state["conversation"][-1]
    
    # Collect tool calls and results
    calls_and_results = []
    
    for part in last_message.parts:
        if part.function_call:
            call = part.function_call
            start = time.time()
            
            try:
                result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
                error = None
            except Exception as e:
                result = None
                error = e
            
            seconds = round(time.time() - start, 2)
            
            # Record the tool step
            result_or_error = error if error else result
            state["steps"].append(make_tool_step(call.name, result_or_error, seconds))
            
            # Store tool result for handler.py citations (skip errors)
            if not error:
                state["tool_results"].append({"name": call.name, "data": result})
            
            # Collect for tool_reply
            calls_and_results.append((call, result_or_error))
    
    # Create tool reply message
    tool_reply_msg = tool_reply(calls_and_results)
    state["conversation"].append(tool_reply_msg)
    
    return state


def route_after_model(state: AgentState) -> Literal["tools", "__end__"]:
    """Route to tools if the model requested them and we haven't hit the limit, else end."""
    last_message = state["conversation"][-1]
    
    # Check if the model requested tools
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    # Route to tools if requested and under the limit, else end
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "ai_calls": 0,
        "steps": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", route_after_model)
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile and invoke
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply text from the last assistant message
    reply = ""
    for content in reversed(final_state["conversation"]):
        if content.role == "model":
            reply = "".join(part.text for part in content.parts if part.text and not part.thought).strip()
            break
    
    # Return the result
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
