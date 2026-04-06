from crewai import Crew, Process
from tasks.summary_tasks import create_summary_task
from tasks.library_tasks import create_save_summary_task
from agents.summary_agent import summary_agent
from agents.library_agent import library_agent
from typing import Optional


def run_summary_crew(
    title: str,
    description: str,
    url: str,
    clerk_id: Optional[str] = None,
) -> str:
    """
    Generates a Gemini 2.5 Flash summary.
    If clerk_id is provided, chains a second task to persist
    the summary into articles.content for the user's saved copy.
    """
    summarize_task = create_summary_task(title, description, url)
    agents = [summary_agent]
    tasks = [summarize_task]

    if clerk_id:
        persist_task = create_save_summary_task(
            clerk_id=clerk_id,
            url=url,
            summary="",  # filled via context from summarize_task output
        )
        # Pass summarize_task output as context so the agent uses the real summary
        persist_task.context = [summarize_task]
        persist_task.description = (
            f"Take the summary generated in the previous task and persist it "
            f"into the database for Clerk user '{clerk_id}', article URL '{url}'. "
            "Use database_operations with operation='save_summary'. "
            "The summary text is the full output of the previous task."
        )
        agents.append(library_agent)
        tasks.append(persist_task)

    crew = Crew(
        agents=agents,
        tasks=tasks,
        process=Process.sequential,
        verbose=True,
    )
    crew.kickoff()

    # Return just the summary text (first task output)
    return summarize_task.output.raw if summarize_task.output else ""