from crewai import Task
from agents.news_agent import news_agent

def create_fetch_headlines_task(category: str = None) -> Task:
    topic = category if category else "top world news headlines today"
    return Task(
        description=(
            f"Fetch the latest 20 news articles about '{topic}' using the news_api_fetch tool. "
            "Ensure every article has a non-null title and URL. "
            "Return as a JSON-serializable Python list of dicts."
        ),
        expected_output=(
            "A Python list of up to 20 article dicts with: "
            "title, description, url, image, published_at, source."
        ),
        agent=news_agent,
    )