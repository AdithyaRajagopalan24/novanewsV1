from crewai import Task
from agents.summary_agent import summary_agent

def create_summary_task(
    title: str,
    description: str,
    url: str,
) -> Task:
    return Task(
        description=(
            f"Generate a 2-sentence AI summary for the following article:\n"
            f"Title: {title}\n"
            f"Description: {description}\n"
            f"URL: {url}\n\n"
            "Use the gemini_summarize tool. Return only the plain-text summary. "
            "Do not add any preamble, headers, or markdown."
        ),
        expected_output=(
            "A plain string containing exactly 2 complete sentences summarizing "
            "the article. No bullet points, no markdown, no extra text."
        ),
        agent=summary_agent,
        async_execution=False,
    )