from crewai import Agent
from tools.newsapi_tool import NewsAPIFetchTool
from agents.news_agent import get_llm

search_tool = NewsAPIFetchTool()

search_agent = Agent(
    role="News Search Specialist",
    goal=(
        "Find the most relevant news articles matching the user's search "
        "query or selected category with high precision."
    ),
    backstory=(
        "You are a research librarian who specializes in information retrieval. "
        "Given a keyword or topic, you craft the best possible search to surface "
        "recent, relevant articles. You understand that 'Technology' means tech "
        "industry news, 'Science' means research breakthroughs, and so on."
    ),
    tools=[search_tool],
    llm=get_llm(),
    verbose=True,
    allow_delegation=False,
    max_iter=3,
)