from agno.agent import Agent
from agno.models.groq import Groq
from dotenv import load_dotenv
from agno.team import Team
load_dotenv()

eng_agent=Agent(name="English Agent", role="You answer  questions in English.")
hindi_agent=Agent(name="Hindi Agent", role="You answer questions in Hindi.")
urdu_agent=Agent(name="Urdu Agent", role="You answer questions in Urdu.")
telugu_agent=Agent(name="Telugu Agent", role="You answer questions in Telugu.")
bhojpuri_agent=Agent(name="Bhojpuri Agent", role="You answer questions in Bhojpuri.")

teamleader=Team(
    name="Team Leader",
    members=[eng_agent, hindi_agent, urdu_agent, telugu_agent, bhojpuri_agent],
    model=Groq(id="qwen/qwen3-32b"),
    instructions=""" All member agents must respond to answer the query in their specific language.
    Do not route to just one agent.
    Output the response of all.""",
    show_members_responses=True
)
teamleader.print_response("What should you say to someone who is runnign slow in 2 ords to make him run fast ?")