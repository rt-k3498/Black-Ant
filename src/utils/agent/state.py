from typing import TypedDict, Annotated
import os
import torch
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph.message import add_messages
from ....models.R3_core_sum.model import summarizer as summarizer_model, tokenizer as summarizer_tokenizer, max_chunk_size as summarizer_max_chunk_size
from ....models.R3_nano_q4.model import context_budget


def context_limit_reducer(left, right) -> list[BaseMessage]:
    max_context_length = context_budget.get("input_limit", 1000)

    messages = add_messages(left, right)

    def character_count():
        return sum(
            len(message.content if isinstance(message.content, str) else str(message.content))
            + len(str(getattr(message, "tool_calls", None) or ""))
            for message in messages
        )

    def formatMessagesAsTokenChunks(messages: list[BaseMessage]):
        _messagesString = ""
        for message in messages:
            if isinstance(message, SystemMessage):
                continue
            if isinstance(message, HumanMessage):
                _messagesString += f"Human: {message.content}\n"
            if isinstance(message, AIMessage):
                _messagesString += f"AI: {message.content}\nAI Tool Calls: {message.tool_calls}\n" 
            if isinstance(message, ToolMessage):
                _messagesString += f"Tool: {message.content}\n"
        tokensBatches = summarizer_tokenizer(_messagesString, return_tensors="pt", truncation=True, stride=128, padding=True, max_length=summarizer_max_chunk_size).to("cuda")
        return tokensBatches


    while character_count() > max_context_length:
        system_messages = [message for message in messages if isinstance(message, SystemMessage)]
        _messages = [message for message in messages if not isinstance(message, SystemMessage)]
        _messageTokenChunks = formatMessagesAsTokenChunks(_messages)
        _outputSummarizedChunks = []

        for chunk in _messageTokenChunks:
            with torch.inference_mode():
                _output = summarizer_model.generate(**chunk, max_new_tokens=(max_context_length//2), min_length=0, num_beams=1, do_sample=False)

            _outputSummarizedChunks.append(summarizer_tokenizer.decode(_output[0], skip_special_tokens=True))

        messages = [
            *system_messages,
            *[HumanMessage(content=chunk) for chunk in _outputSummarizedChunks],
        ]

    return messages

class State(TypedDict):
    messages: Annotated[list[BaseMessage], context_limit_reducer]
