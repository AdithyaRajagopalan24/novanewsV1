from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import google.generativeai as genai
import os

class GeminiSummaryInput(BaseModel):
    article_title: str = Field(description="The headline/title of the article.")
    article_description: str = Field(
        description="The description or body snippet of the article."
    )
    article_url: str = Field(
        description="The URL of the full article for context."
    )

class GeminiSummaryTool(BaseTool):
    name: str = "gemini_summarize"
    description: str = (
        "Uses Google Gemini 2.5 Flash to generate a concise 2-sentence "
        "AI summary of a news article. Input the title and description. "
        "Returns a plain-text summary string."
    )
    args_schema: type[BaseModel] = GeminiSummaryInput

    def _run(
        self,
        article_title: str,
        article_description: str,
        article_url: str,
    ) -> str:
        genai.configure(api_key=os.environ["GEMINI_API_KEY"])
        model = genai.GenerativeModel("gemini-2.5-flash")

        prompt = (
            "You are a news summarizer. Given the article title and description "
            "below, write exactly 2 clear, informative sentences summarizing the "
            "key points. Be factual and neutral. Do not editorialize.\n\n"
            f"Title: {article_title}\n"
            f"Description: {article_description}\n"
            f"Source URL: {article_url}\n\n"
            "Summary (2 sentences only):"
        )

        response = model.generate_content(prompt)
        return response.text.strip()