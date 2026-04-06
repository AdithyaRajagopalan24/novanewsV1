from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Literal, Optional
import json
import uuid
from db.connection import get_session
from db.models import User, Article


def _get_or_create_user(session, clerk_id: str) -> str:
    user = session.query(User).filter_by(external_id=clerk_id).first()
    if not user:
        user = User(id=str(uuid.uuid4()), external_id=clerk_id)
        session.add(user)
        session.commit()
        session.refresh(user)
    return user.id


def _pack_content(url, image, source, description, summary=None) -> str:
    return json.dumps({
        "url": url or "",
        "image": image or "",
        "source": source or "",
        "description": description or "",
        "summary": summary or "",
    })


def _unpack(article: Article) -> dict:
    try:
        content = json.loads(article.content or "{}")
    except json.JSONDecodeError:
        content = {}
    return {
        "id": article.id,
        "title": article.title,
        "url": content.get("url", ""),
        "image": content.get("image", ""),
        "source": content.get("source", ""),
        "description": content.get("description", ""),
        "summary": content.get("summary") or None,
        "saved_at": str(article.created_at),
    }


class DatabaseToolInput(BaseModel):
    operation: Literal[
        "save_article",
        "get_library",
        "delete_article",
        "save_summary",
    ] = Field(description="DB operation to perform.")
    clerk_id: str = Field(description="Clerk user sub (external_id).")
    url:         Optional[str] = Field(default=None)
    title:       Optional[str] = Field(default=None)
    image:       Optional[str] = Field(default=None)
    source:      Optional[str] = Field(default=None)
    description: Optional[str] = Field(default=None)
    summary:     Optional[str] = Field(default=None)


class DatabaseTool(BaseTool):
    name: str = "database_operations"
    description: str = (
        "CRUD operations on the PostgreSQL database for a user's saved article "
        "library. Pass clerk_id (Clerk user sub). "
        "Operations: 'save_article', 'get_library', 'delete_article', 'save_summary'."
    )
    args_schema: type[BaseModel] = DatabaseToolInput

    def _run(
        self,
        operation: str,
        clerk_id: str,
        url: Optional[str] = None,
        title: Optional[str] = None,
        image: Optional[str] = None,
        source: Optional[str] = None,
        description: Optional[str] = None,
        summary: Optional[str] = None,
    ) -> str:
        with get_session() as session:
            internal_uid = _get_or_create_user(session, clerk_id)

            if operation == "save_article":
                existing = session.query(Article).filter_by(user_id=internal_uid).all()
                for a in existing:
                    try:
                        c = json.loads(a.content or "{}")
                        if c.get("url") == url:
                            return json.dumps({"status": "already_saved", "id": a.id})
                    except json.JSONDecodeError:
                        pass
                article = Article(
                    id=str(uuid.uuid4()),
                    title=title,
                    content=_pack_content(url, image, source, description),
                    user_id=internal_uid,
                )
                session.add(article)
                session.commit()
                return json.dumps({"status": "saved", "id": article.id})

            elif operation == "get_library":
                articles = (
                    session.query(Article)
                    .filter_by(user_id=internal_uid)
                    .order_by(Article.created_at.desc())
                    .all()
                )
                return json.dumps([_unpack(a) for a in articles])

            elif operation == "delete_article":
                articles = session.query(Article).filter_by(user_id=internal_uid).all()
                for a in articles:
                    try:
                        c = json.loads(a.content or "{}")
                        if c.get("url") == url:
                            session.delete(a)
                            session.commit()
                            return json.dumps({"status": "deleted"})
                    except json.JSONDecodeError:
                        pass
                return json.dumps({"status": "not_found"})

            elif operation == "save_summary":
                articles = session.query(Article).filter_by(user_id=internal_uid).all()
                for a in articles:
                    try:
                        c = json.loads(a.content or "{}")
                        if c.get("url") == url:
                            c["summary"] = summary
                            a.content = json.dumps(c)
                            session.commit()
                            return json.dumps({"status": "summary_saved"})
                    except json.JSONDecodeError:
                        pass
                return json.dumps({"error": "Article not found in library."})

            return json.dumps({"error": "Unknown operation."})