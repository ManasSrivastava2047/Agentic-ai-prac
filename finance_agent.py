from dotenv import load_dotenv

from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.yfinance import YFinanceTools
from agno.tools.duckduckgo import DuckDuckGoTools

load_dotenv()

finance_tools = YFinanceTools()

web_tools = DuckDuckGoTools()

agent = Agent(
    model=Groq(id="qwen/qwen3-32b"),

    tools=[
        finance_tools,
        web_tools,
    ],

    markdown=True,
    add_datetime_to_context=True,
    debug_mode=True,

    description="""
You are a professional investment analyst.
Use Yahoo Finance as the primary source.
Use DuckDuckGo only if Yahoo Finance cannot provide the requested information.
""",

    instructions=[
        """
Always follow this workflow:

1. Use YFinanceTools FIRST.
2. Never use DuckDuckGo unless YFinanceTools cannot answer.
3. If analyst recommendations are unavailable from Yahoo Finance,
   explicitly say:
   'Yahoo Finance did not return analyst recommendation data.'
4. If using DuckDuckGo, search using:
   'NVIDIA analyst ratings Yahoo Finance'
   'NVIDIA analyst consensus'
   'NVIDIA price target'
5. Present the response as markdown tables.
6. Never hallucinate analyst recommendations.
7. Mention which tool supplied each piece of information.
"""
    ],
)

agent.print_response(
    """
Provide a detailed report on NVDA including:

1. Current stock price
2. Analyst recommendation consensus
3. Mean price target
4. Recent analyst upgrades or downgrades
5. Company fundamentals
6. Recent company news

Use YFinance first.
Only use DuckDuckGo if Yahoo Finance lacks the data.
""",
    markdown=True,
)