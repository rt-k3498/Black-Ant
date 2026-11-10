from .llm import LLM
from .tools import tools
from .state import State
from langgraph.prebuilt import ToolNode, tools_condition

llm = LLM(tools=tools)

tool_node = ToolNode(tools)

async def call_model(state: State) -> State:
    response = await llm.invoke(state["messages"])
    return {"messages": [response]}