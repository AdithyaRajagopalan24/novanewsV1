from crewai import Agent
from tools.database_tool import DatabaseTool
from agents.news_agent import get_llm

db_tool = DatabaseTool()

library_agent = Agent(
    role="Personal Library Manager",
    goal=(
        "Manage a user's saved article library reliably — saving bookmarks, "
        "retrieving the library, attaching AI summaries, and removing articles "
        "cleanly from the database."
    ),
    backstory=(
        "You are a meticulous personal archivist who maintains a user's reading "
        "collection. You handle all database operations with precision, ensuring "
        "no duplicate saves, correct user scoping, and accurate retrieval."
    ),
    tools=[db_tool],
    llm=get_llm(),
    verbose=True,
    allow_delegation=False,
    max_iter=2,
)