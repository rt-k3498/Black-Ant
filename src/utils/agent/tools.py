from langchain.tools import tool
from ..internet.search_engine import search_engine
import os
import asyncio

MAX_TOOL_RESULT_CHARS = int(os.getenv("MAX_TOOL_RESULT_CHARS", 6000))

def limit_tool_result(content: str) -> str:
    if len(content) <= MAX_TOOL_RESULT_CHARS:
        return content
    return content[:MAX_TOOL_RESULT_CHARS] + "\n[Result truncated to limit context usage.]"

@tool
async def search_tool(query: str) -> str:
    """
    A tool that searches the web to find relevant information based on the provided query. It returns a list of tuples containing the title, URL, and snippet of each search result.
    """
    try:
        results = await search_engine.search(query)
    except Exception as exc:
        return f"{exc}. The search failed; this does not mean there are no results."
    if results:
        return limit_tool_result("\n".join([f"Title: {title}\nURL: {url}\nSnippet: {snippet}\n" for title, url, snippet in results]))
    else:
        return "No results found."

@tool 
async def visit_url_tool(url: str) -> str:
    """
    A tool that visits a given URL and returns the content of the page in markdown format.
    """
    try:
        content = await search_engine.visit_url(url)
    except Exception as exc:
        return str(exc)
    if content:
        return limit_tool_result(f"URL: {url}\n\n{content}")
    else:
        return "Failed to retrieve content from the URL."

@tool
async def read_file_tool(file_name: str, start_line: int = None, end_line: int = None) -> str:
    """
    A tool that reads the content of a specified file, with optional line range (start_line, end_line), and returns it as a string. If the file does not exist or cannot be read, it returns an error message.
    """
    content = None
    try: 
        with open(file_name, 'r') as file:
            lines = file.readlines()
            lines = lines[start_line if start_line is not None else 0:end_line if end_line is not None else len(lines)]
            content = ''.join(lines)
    except Exception as exc:
        return str(exc)
    if content:
        return limit_tool_result(f"File: {file_name}\n\n{content}")
    else: 
        return "Failed to read content from the file."

@tool
async def write_file_tool(file_name: str, content: str, start_line: int = None, end_line: int = None) -> None:
    """
    A tool that writes the provided content to a specified file, with optional line range (start_line, end_line). If the file does not exist, it will be created. If the file cannot be written to, it returns an error message.
    """
    pass

@tool
async def Run_command_tool(command: str) -> str:
    """
    A tool that runs a command in the system shell and returns the output. 
    """
    print(f"Command to run: {command}")
    permission_granted = input("Do you want to allow this command to run? (yes/no): ").strip().lower()
    if permission_granted != "yes":
        return "Command execution denied by user."
    try: 
        process = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        output_bytes, error_output_bytes = await process.communicate()

        output = output_bytes.decode('utf-8') if output_bytes else ""
        error_output = error_output_bytes.decode('utf-8') if error_output_bytes else ""
        
        if error_output:
            return error_output
        
        return output
    except Exception as exc:
        return str(exc)

        

tools = [search_tool, visit_url_tool, read_file_tool, Run_command_tool]
