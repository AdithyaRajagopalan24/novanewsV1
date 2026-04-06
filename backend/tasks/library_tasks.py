from crewai import Task
from agents.library_agent import library_agent
from typing import Optional


def create_save_article_task(
    clerk_id: str,
    url: str,
    title: str,
    source: Optional[str],
    image: Optional[str],
    description: Optional[str],
) -> Task:
    return Task(
        description=(
            f"Save this article to the database for Clerk user '{clerk_id}':\n"
            f"  URL: {url}\n"
            f"  Title: {title}\n"
            f"  Source: {source}\n"
            "Use database_operations with operation='save_article'. "
            "Pass clerk_id — the tool will resolve the internal user id automatically. "
            "Handle duplicates gracefully (idempotent)."
        ),
        expected_output=(
            "JSON string with 'status': 'saved' and the new article id, "
            "or 'already_saved' if it was a duplicate."
        ),
        agent=library_agent,
    )


def create_get_library_task(clerk_id: str) -> Task:
    return Task(
        description=(
            f"Retrieve all saved articles for Clerk user '{clerk_id}'. "
            "Use database_operations with operation='get_library'. "
            "Return newest first."
        ),
        expected_output=(
            "JSON string — a list of article objects each with: "
            "id, title, url, image, source, description, summary, saved_at."
        ),
        agent=library_agent,
    )


def create_delete_article_task(clerk_id: str, url: str) -> Task:
    return Task(
        description=(
            f"Remove the article with URL '{url}' from Clerk user '{clerk_id}' library. "
            "Use database_operations with operation='delete_article'."
        ),
        expected_output="JSON string with status='deleted' or status='not_found'.",
        agent=library_agent,
    )


def create_save_summary_task(
    clerk_id: str,
    url: str,
    summary: str,
) -> Task:
    return Task(
        description=(
            f"Persist this AI summary into the content field of the article "
            f"with URL '{url}' for Clerk user '{clerk_id}'.\n"
            f"Summary: \"{summary}\"\n"
            "Use database_operations with operation='save_summary'."
        ),
        expected_output="JSON string with status='summary_saved' or an error.",
        agent=library_agent,
    )