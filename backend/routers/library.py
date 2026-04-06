from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
import json
from auth.clerk import get_current_user
from crews.library_crew import (
    run_save_article_crew,
    run_get_library_crew,
    run_delete_article_crew,
)

router = APIRouter()


class SaveArticleRequest(BaseModel):
    url: str
    title: str
    source: Optional[str] = None
    image: Optional[str] = None
    description: Optional[str] = None


class DeleteArticleRequest(BaseModel):
    url: str


@router.get("/")
async def get_library(user: dict = Depends(get_current_user)):
    """
    Returns the authenticated user's saved articles.
    clerk_id = user["sub"] from Clerk JWT.
    Crew: LibraryCrew → get_library_task → DatabaseTool(get_library)
    """
    clerk_id = user["sub"]
    raw = run_get_library_crew(clerk_id=clerk_id)
    try:
        articles = json.loads(raw)
    except Exception:
        articles = []
    return {"articles": articles}


@router.post("/save")
async def save_article(
    body: SaveArticleRequest,
    user: dict = Depends(get_current_user),
):
    """
    Saves article to the user's library.
    Crew: LibraryCrew → save_article_task → DatabaseTool(save_article)
    User row is auto-provisioned in users table if first save.
    """
    clerk_id = user["sub"]
    raw = run_save_article_crew(
        clerk_id=clerk_id,
        url=body.url,
        title=body.title,
        source=body.source,
        image=body.image,
        description=body.description,
    )
    try:
        return json.loads(raw)
    except Exception:
        return {"status": "error", "detail": raw}


@router.delete("/delete")
async def delete_article(
    body: DeleteArticleRequest,
    user: dict = Depends(get_current_user),
):
    """
    Removes an article from the user's library.
    Crew: LibraryCrew → delete_article_task → DatabaseTool(delete_article)
    """
    clerk_id = user["sub"]
    raw = run_delete_article_crew(clerk_id=clerk_id, url=body.url)
    try:
        return json.loads(raw)
    except Exception:
        return {"status": "error", "detail": raw}