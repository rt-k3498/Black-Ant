from typing import TypedDict, Annotated
import os
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph.message import add_messages


def context_limit_reducer(left, right) -> list[BaseMessage]:
    max_context_length = int(os.getenv("MAX_CONTEXT_LENGTH", "5000"))
    if max_context_length <= 0:
        raise ValueError("MAX_CONTEXT_LENGTH must be a positive character count")

    messages = add_messages(left, right)

    def character_count():
        return sum(
            len(message.content if isinstance(message.content, str) else str(message.content))
            + len(str(getattr(message, "tool_calls", None) or ""))
            for message in messages
        )

    while character_count() > max_context_length:
        turn_starts = [
            index for index, message in enumerate(messages)
            if isinstance(message, HumanMessage)
        ]
        if len(turn_starts) < 2:
            break
        # Remove a whole old turn, never an individual tool call or result.
        next_turn = turn_starts[1]
        messages = [
            message for message in messages[:next_turn]
            if isinstance(message, SystemMessage)
        ] + messages[next_turn:]

    return messages

class State(TypedDict):
    messages: Annotated[list[BaseMessage], context_limit_reducer]
