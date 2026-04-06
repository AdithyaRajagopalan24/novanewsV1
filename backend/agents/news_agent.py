from crewai import Agent
from tools.newsapi_tool import NewsAPIFetchTool
from langchain_google_genai import ChatGoogleGenerativeAI
import os

def get_llm():
    return f"gemini/gemini-2.5-flash"

news_fetch_tool = NewsAPIFetchTool()

news_agent = Agent(
    role="Global News Curator",
    goal=(
        "Fetch the most relevant and recent global news headlines, ensuring "
        "articles are clean, well-sourced, and cover a variety of topics."
    ),
    backstory=(
        "You are a seasoned news editor with 20 years of experience at major "
        "wire services. You have an eye for important, credible stories and "
        "know how to curate a feed that is informative and diverse. You always "
        "verify that articles have real titles and accessible URLs."
    ),
    tools=[news_fetch_tool],
    llm=get_llm(),
    verbose=True,
    allow_delegation=False,
    max_iter=3,
)