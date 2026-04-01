from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional, Tuple
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_tool_calling_agent, AgentExecutor
from tools import build_tools

load_dotenv()


class ResearchResponse(BaseModel):
    topic: str
    summary: str
    sources: list[str] = []
    tools_used: list[str] = []


def build_llm():
    """
    Create the LLM client used by the agent.

    Configuration:
    - Set `GEMINI_MODEL` to override the default model name.
    - Provide `GOOGLE_API_KEY` (or `GEMINI_API_KEY`) in your environment.
    - Set `GEMINI_MAX_RETRIES` (default 0) to control retry behavior.
    """
    model = os.getenv("GEMINI_MODEL") or "gemini-2.0-flash"
    try:
        max_retries = int(os.getenv("GEMINI_MAX_RETRIES") or "0")
    except ValueError:
        max_retries = 0
    # ChatGoogleGenerativeAI will read GOOGLE_API_KEY or GEMINI_API_KEY.
    return ChatGoogleGenerativeAI(model=model, max_retries=max_retries)


def build_parser() -> PydanticOutputParser:
    """Return an output parser that validates the agent's final response."""
    return PydanticOutputParser(pydantic_object=ResearchResponse)


def build_prompt(parser: PydanticOutputParser) -> ChatPromptTemplate:
    """Create the system/human prompt with strict output formatting instructions."""
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "You are a research assistant.\n"
                    "Answer the user query and use tools when helpful.\n"
                    "Return ONLY valid JSON that matches the schema below.\n"
                    "{format_instructions}"
                ),
            ),
            ("placeholder", "{chat_history}"),
            ("human", "{query}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )
    return prompt.partial(format_instructions=parser.get_format_instructions())


def build_agent_executor(
    *,
    verbose: bool = False,
    llm: Optional[ChatGoogleGenerativeAI] = None,
    parser: Optional[PydanticOutputParser] = None,
) -> Tuple[AgentExecutor, PydanticOutputParser]:
    """
    Build the tool-calling agent executor.

    Returns the executor plus the parser used to validate the final output.
    """
    _parser = parser or build_parser()
    _llm = llm or build_llm()

    prompt = build_prompt(_parser)
    tools = build_tools()

    agent = create_tool_calling_agent(llm=_llm, prompt=prompt, tools=tools)
    executor = AgentExecutor(agent=agent, tools=tools, verbose=verbose)
    return executor, _parser


def parse_research_response(parser: PydanticOutputParser, raw_output: str) -> ResearchResponse:
    """Parse/validate the agent's final output into a `ResearchResponse`."""
    return parser.parse(raw_output)


def research(query: str, *, verbose: bool = False) -> ResearchResponse:
    """Run a single research query and return a validated structured response."""
    executor, parser = build_agent_executor(verbose=verbose)
    raw_response = executor.invoke({"query": query})
    raw_output = raw_response.get("output")
    if not isinstance(raw_output, str):
        raise TypeError(f"Expected agent output to be a string, got {type(raw_output).__name__}")
    return parse_research_response(parser, raw_output)


def main() -> None:
    """Simple CLI entrypoint."""
    query = input("What can I help you research? ").strip()
    if not query:
        raise SystemExit("Empty query.")

    try:
        structured_response = research(query, verbose=True)
        print(structured_response.model_dump_json(indent=2))
    except Exception as e:
        raise SystemExit(f"Error: {e}")


if __name__ == "__main__":
    main()