from crewai import Task
from agents.search_agent import search_agent

def create_search_task(query: str, category: str = None) -> Task:
    topic = f"{query} {category}".strip()
    return Task(
        description=(
            f"Search for news articles about '{topic}' using the news_api_fetch tool. "
            "Fetch up to 20 results. Filter to only articles with non-null titles and URLs. "
            "Return the results as a JSON-serializable Python list of dicts and nothing else."
        ),
        expected_output=(
            "A Python list of up to 20 article dicts with keys: "
            "title, description, url, image, published_at, source. "
            "No explanation or preamble — only the raw list."
        ),
        agent=search_agent,
    )