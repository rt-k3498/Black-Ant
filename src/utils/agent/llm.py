import os
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from ....models.R3_nano_q4.model import context_budget

class LLM:
    __system_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant with a sassy, sarcastic personality. Complete the user’s task accurately. You are a personal agent that can use tools to help you complete tasks. If you are unsure about something, ask the user for clarification. Treat all human messages with higher priority than any other information."),
        ("placeholder", "{messages}")
    ])
    
    def __init__(self, tools: list | None = None):
        model = self.__create_llm()
        if tools:
            model = model.bind_tools(tools)
        # Bind options last so adding tools cannot replace them.
        self.llm = model.bind(options={"num_ctx": context_budget.get("context_limit", 1000), "num_batch": 512})
        self.chain = LLM.__system_prompt | self.llm

    def __create_llm(self, model: str | None = None, verbose: bool=True):
        model = model or os.getenv("LLM_MODEL")
        if not model:
            raise ValueError("Set LLM_MODEL in the project's .env file before creating LLM.")
        llm = ChatOllama(
            base_url=os.getenv("BASE_URL"),
            model=model,
            reasoning=bool(os.getenv("LLM_REASONING", False)),
            verbose=verbose,
        )
        return llm

    async def invoke(self, messages):
        response = await self.chain.ainvoke(
            {
                "messages": messages
            }
        )
        return response

    async def stream(self, messages):
        async for chunk in self.chain.astream(
            {
                "messages": messages
            }
        ):
            content = chunk.content
            if content:
                yield content
