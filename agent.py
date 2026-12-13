"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The agent's state as it loops between AI calls and tool calls."""
    conversation: list  # list of types.Content
    reply: str
    steps: list  # list of step dicts for the "What I did" trace
    ai_calls: int
    tokens: dict  # input_tokens, output_tokens, total_tokens
    tool_results: list  # list of {"name": str, "data": any}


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
    # Get the tools list once at the start
    tools = await list_tools(session)
    
    # Define the model step (calls AI, updates conversation/reply/tokens/steps)
    async def model_step(state: AgentState) -> dict:
        conversation = state["conversation"]
        ai_calls = state["ai_calls"]
        tokens = state["tokens"]
        steps = state["steps"]
        reply = state["reply"]
        
        # Call the model with the current conversation
        result = await call_model(conversation, tools)
        
        # Append the model's response to the conversation
        conversation = conversation + [result["content"]]
        
        # Increment AI call counter
        ai_calls += 1
        
        # Add usage metadata to cumulative tokens
        usage = result["usage_metadata"]
        tokens = {
            "input_tokens": tokens["input_tokens"] + usage["input_tokens"],
            "output_tokens": tokens["output_tokens"] + usage["output_tokens"],
            "total_tokens": tokens["total_tokens"] + usage["total_tokens"],
        }
        
        # Add AI step to the trace
        steps = steps + [ai_step(ai_calls, result)]
        
        # If the model gave a text answer, set it as the reply
        if result["text"]:
            reply = result["text"]
        
        return {
            "conversation": conversation,
            "ai_calls": ai_calls,
            "tokens": tokens,
            "steps": steps,
            "reply": reply,
        }
    
    # Define the tool step (runs requested tools, updates tool_results/steps/conversation)
    async def tool_step_node(state: AgentState) -> dict:
        conversation = state["conversation"]
        steps = state["steps"]
        tool_results = state["tool_results"]
        
        # Get tool calls from the last message (the model's last response)
        last_content = conversation[-1]
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                # Call the tool through MCP
                result = await call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                result = e
            
            duration = time.time() - start
            
            # Add to tool_results for handler's citation extraction
            tool_results = tool_results + [{"name": call.name, "data": result}]
            
            # Add tool step to the trace
            steps = steps + [tool_step(call.name, result, duration)]
            
            # Collect for tool_reply
            calls_and_results.append((call, result))
        
        # Append tool results to conversation for Gemini to read
        conversation = conversation + [tool_reply(calls_and_results)]
        
        return {
            "conversation": conversation,
            "steps": steps,
            "tool_results": tool_results,
        }
    
    # Routing function after model step
    def should_continue(state: AgentState) -> str:
        # If we have a reply or hit the limit, stop
        if state["reply"] or state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts)
        
        if has_tool_calls:
            return "tool"
        else:
            return END
    
    # Routing function after tool step
    def after_tools(state: AgentState) -> str:
        # If we've hit the AI call limit, stop
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        # Otherwise, go back to the model to process tool results
        return "model"
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tool", tool_step_node)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue)
    graph.add_conditional_edges("tool", after_tools)
    
    # Compile the graph
    app = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "tokens": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
        "tool_results": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["tokens"]["input_tokens"],
        "output_tokens": final_state["tokens"]["output_tokens"],
        "total_tokens": final_state["tokens"]["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
