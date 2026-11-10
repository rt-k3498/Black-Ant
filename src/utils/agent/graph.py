from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import tools_condition
from .nodes import call_model, tool_node
from .state import State
from langgraph.checkpoint.memory import MemorySaver

builder = StateGraph(State)
builder.add_node("agent", call_model)
builder.add_node("tools", tool_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition )
builder.add_edge("tools", "agent")

checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)


