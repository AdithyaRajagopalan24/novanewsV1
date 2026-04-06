from crewai import Crew, Process
from tasks.library_tasks import (
    create_save_article_task,
    create_get_library_task,
    create_delete_article_task,
    create_save_summary_task,
)
from agents.library_agent import library_agent
from typing import Optional


def run_save_article_crew(
    clerk_id: str,
    url: str,
    title: str,
    source: Optional[str] = None,
    image: Optional[str] = None,
    description: Optional[str] = None,
) -> str:
    task = create_save_article_task(clerk_id, url, title, source, image, description)
    return str(Crew(agents=[library_agent], tasks=[task], process=Process.sequential, verbose=True).kickoff())


def run_get_library_crew(clerk_id: str) -> str:
    task = create_get_library_task(clerk_id)
    return str(Crew(agents=[library_agent], tasks=[task], process=Process.sequential, verbose=True).kickoff())


def run_delete_article_crew(clerk_id: str, url: str) -> str:
    task = create_delete_article_task(clerk_id, url)
    return str(Crew(agents=[library_agent], tasks=[task], process=Process.sequential, verbose=True).kickoff())


def run_save_summary_crew(clerk_id: str, url: str, summary: str) -> str:
    task = create_save_summary_task(clerk_id, url, summary)
    return str(Crew(agents=[library_agent], tasks=[task], process=Process.sequential, verbose=True).kickoff())