from crewai import Crew, Process
from tasks.news_tasks import create_fetch_headlines_task
from agents.news_agent import news_agent
from typing import Optional

def run_headline_crew(category: Optional[str] = None) -> str:
    """
    Fetches top headlines. Returns a JSON string of articles.
    """
    task = create_fetch_headlines_task(category=category)

    crew = Crew(
        agents=[news_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()
    return str(result)