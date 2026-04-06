from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import httpx
import os
from typing import Optional

class NewsAPIFetchInput(BaseModel):
    query: str = Field(description="Search query or topic to find news about.")
    page_size: int = Field(default=20, description="Number of results.")

class NewsAPIFetchTool(BaseTool):
    name: str = "news_api_fetch"
    description: str = (
        "Fetches news articles from Serper Google News. "
        "Pass any query — topic, keyword, category, anything. "
        "Returns a list of articles with title, description, url, source, published_at."
    )
    args_schema: type[BaseModel] = NewsAPIFetchInput

    def _run(self, query: str, page_size: int = 20) -> str:
        url = "https://google.serper.dev/news"
        headers = {
            "X-API-KEY": os.environ["SERPER_API_KEY"],
            "Content-Type": "application/json",
        }
        payload = {"q": query, "num": page_size}
        response = httpx.post(url, json=payload, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()

        articles = []
        for item in data.get("news", []):
            articles.append({
                "title": item.get("title", ""),
                "description": item.get("snippet", ""),
                "url": item.get("link", ""),
                "image": item.get("imageUrl", ""),
                "published_at": item.get("date", ""),
                "source": item.get("source", ""),
            })
        return str(articles[:page_size])