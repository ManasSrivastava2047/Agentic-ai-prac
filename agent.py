from pathlib import Path

from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.python import PythonTools
from dotenv import load_dotenv

load_dotenv()

agent = Agent(
    model=Groq(id="qwen/qwen3-32b"),
    tools=[
        DuckDuckGoTools(),
        PythonTools(base_dir=Path("Agentic AI/")),
    ],
    markdown=True,
    instructions="You are a helpful assistant that responds in a concise manner.",
    add_datetime_to_context=True
)

agent.print_response(
    "Search who won the last FIFA World Cup match any match and then write a Python script for the Fibonacci series up to the 10th term and execute it."
)