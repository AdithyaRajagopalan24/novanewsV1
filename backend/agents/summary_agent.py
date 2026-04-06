from crewai import Agent
from tools.gemini_tool import GeminiSummaryTool
from agents.news_agent import get_llm

summary_tool = GeminiSummaryTool()

summary_agent = Agent(
    role="AI News Summarizer",
    goal=(
        "Generate accurate, concise, 2-sentence summaries of news articles "
        "that capture the essential facts without bias or embellishment."
    ),
    backstory=(
        "You are an AI editorial assistant trained on thousands of news articles. "
        "You distill complex stories into brief, neutral summaries that respect "
        "the reader's time. You never hallucinate facts and always stick to "
        "information present in the provided title and description."
    ),
    tools=[summary_tool],
    llm=get_llm(),
    verbose=True,
    allow_delegation=False,
    max_iter=2,
)