from pprint import pprint

from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.db.sqlite import SqliteDb
from dotenv import load_dotenv

load_dotenv()

# Define a user ID
user_id = "manas"

# Create the SQLite database
db = SqliteDb("memory.db")

# Clear previous memories (optional)
db.clear_memories()

agent = Agent(
    model=Groq(id="qwen/qwen3-32b"),
    db=db,
    add_history_to_context=True,
    enable_agentic_memory=True,
    tools=[DuckDuckGoTools()],
    markdown=True,
    instructions="You are a helpful assistant that responds in a concise manner.",
    add_datetime_to_context=True,
)

agent.print_response(
    "Hi! I am Manas. I have a BTech CSE with AIML degree. Tell me the capital of India.",
    user_id=user_id,
)

agent.print_response(
    "What are some famous places to visit there?",
    user_id=user_id,
)
agent.print_response(
    "Remember this permanently: My name is Manas and my favorite programming language is Python.",
    user_id=user_id,
)

memories = agent.get_user_memories(user_id=user_id)

print("\nUser Memories:")
pprint(memories)