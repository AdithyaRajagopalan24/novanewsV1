from crewai import Crew, Process
from tasks.search_tasks import create_search_task
from agents.search_agent import search_agent
from typing import Optional

def run_search_crew(query: str, category: Optional[str] = None) -> str:
    """
    Searches for articles by keyword/category. Returns JSON string.
    """
    task = create_search_task(query=query, category=category)

    crew = Crew(
        agents=[search_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()
    return str(result)