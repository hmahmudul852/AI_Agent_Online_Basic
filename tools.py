from typing import Optional
from langchain_community.tools import WikipediaQueryRun, DuckDuckGoSearchRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain.tools import Tool
from datetime import datetime
from pathlib import Path


def save_to_txt(
    text: Optional[str] = None,
    data: Optional[str] = None,
    input: Optional[str] = None,
    filename: str = "research_output.txt",
) -> str:
    """Append the provided research output to a UTF-8 text file."""
    content = text if text is not None else data if data is not None else input
    if content is None:
        raise ValueError("No text provided to save.")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted_text = f"--- Research Output ---\nTimestamp: {timestamp}\n\n{content}\n\n"

    path = Path(filename)
    with path.open("a", encoding="utf-8") as f:
        f.write(formatted_text)

    return f"Data successfully saved to {filename}"

def build_save_tool() -> Tool:
    """Tool: save structured text output to a local file."""
    return Tool(
        name="save_text_to_file",
        func=save_to_txt,
        description="Saves structured research data to a text file. Accepts text or data input.",
    )


def build_search_tool() -> Tool:
    """
    Tool: web search.

    Note: the underlying DuckDuckGo utility requires the `ddgs` package at runtime.
    """
    search = DuckDuckGoSearchRun()
    return Tool(
        name="search",
        func=search.run,
        description="Search the web for information",
    )


def build_wiki_tool() -> Tool:
    """Tool: Wikipedia lookup (top result summary)."""
    api_wrapper = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=100)
    wiki = WikipediaQueryRun(api_wrapper=api_wrapper)
    return Tool(
        name="wiki",
        func=wiki.run,
        description="Search Wikipedia for a topic and summarize the top result.",
    )


def build_tools() -> list:
    """Create the full tool list for the agent."""
    return [build_search_tool(), build_wiki_tool(), build_save_tool()]

