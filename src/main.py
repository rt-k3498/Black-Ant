import subprocess
import os
from pathlib import Path
import asyncio
from time import perf_counter
from .utils.agent.graph import graph

async def main():
    process = None
    config = {"configurable": {"thread_id": "user-session-1"}} # temporary config for the session
    project_root = Path(__file__).resolve().parent.parent
    log_path = project_root / "static" / "logs" / "ollama.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if os.getenv("OLLAMA_MANAGED_EXTERNALLY") != "1":
        with log_path.open("a") as log:
            process = subprocess.Popen(
                ["ollama", "serve"],
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
    while True:
        prompt = input("Enter your prompt (or type 'exit' to quit): ")
        if prompt.lower().strip() == 'exit':
            break
        response = graph.astream(
            {"messages": [("human", prompt)]}, stream_mode="messages", config=config
        )

        total_tokens = 0
        input_tokens = 0
        output_tokens = 0
        started_at = perf_counter()

        print("\033[33mAssistant:\033[0m ", end='', flush=True)
        async for chunk, metadata in response:
            if metadata.get("langgraph_node") != "agent":
                continue 

            _thinking = chunk.additional_kwargs.get("reasoning_content", False)
            _answering = True if (chunk.content and not _thinking) else False
            usage = chunk.usage_metadata or {}

            if _answering:
                print(f"\033[36m{chunk.content}\033[0m", end='', flush=True)
                
            total_tokens += usage.get("total_tokens", 0)
            input_tokens += usage.get("input_tokens", 0)
            output_tokens += usage.get("output_tokens", 0)


            
        print()  # Print a newline after the streamed output
        total_seconds = perf_counter() - started_at
        tokens_per_second = output_tokens / total_seconds if total_seconds else 0
        print("total tokens used:", total_tokens, "input tokens:", input_tokens, "output tokens:", output_tokens, "total time taken:", round(total_seconds, 2), "tokens per second:", round(tokens_per_second, 2))
    if process is not None:
        process.terminate()

if __name__ == "__main__":
    asyncio.run(main())
