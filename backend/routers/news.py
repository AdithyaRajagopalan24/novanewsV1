from fastapi import APIRouter, Query
from typing import Optional
import ast, json
from crews.headline_crew import run_headline_crew
from crews.search_crew import run_search_crew

router = APIRouter()

def parse_crew_output(raw: str) -> list:
    """Safely parse crew output — handles JSON, Python literals, or plain text."""
    raw = raw.strip()
    if not raw:
        return []
    try:
        result = json.loads(raw)
        if isinstance(result, list):
            return result
    except Exception:
        pass
    try:
        result = ast.literal_eval(raw)
        if isinstance(result, list):
            return result
    except Exception:
        pass
    return []

@router.get("/headlines")
async def get_headlines(category: Optional[str] = Query(None)):
    raw = run_headline_crew(category=category)
    return {"articles": parse_crew_output(str(raw))}

@router.get("/search")
async def search_news(
    q: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
):
    raw = run_search_crew(query=q or "", category=category)
    return {"articles": parse_crew_output(str(raw))}