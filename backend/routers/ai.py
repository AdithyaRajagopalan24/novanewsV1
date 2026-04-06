from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from auth.clerk import get_current_user
from crews.summary_crew import run_summary_crew

router = APIRouter()


class SummarizeRequest(BaseModel):
    title: str
    description: str
    url: str
    save_to_library: bool = False  # If True + article is saved, persist summary to DB


@router.post("/summarize")
async def summarize(
    body: SummarizeRequest,
    user: dict = Depends(get_current_user),
):
    """
    Generates a 2-sentence Gemini 2.5 Flash summary.
    If save_to_library=True, also persists the summary into
    articles.content JSON for the user's saved copy.
    Crew: SummaryCrew (SummaryAgent [+ LibraryAgent if saving])
    """
    clerk_id = user["sub"] if body.save_to_library else None
    summary = run_summary_crew(
        title=body.title,
        description=body.description,
        url=body.url,
        clerk_id=clerk_id,
    )
    return {"summary": summary}