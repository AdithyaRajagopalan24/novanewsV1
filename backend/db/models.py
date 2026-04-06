from sqlalchemy import Column, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    
    id          = Column(String, primary_key=True)
    external_id = Column(String, nullable=False, unique=True)  # Clerk user.sub

    articles = relationship("Article", back_populates="user")


class Article(Base):
    __tablename__ = "articles"

    id         = Column(String, primary_key=True)
    title      = Column(Text, nullable=False)
    content    = Column(Text, nullable=True)   # JSON: {url, image, source, description, summary}
    user_id    = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="articles")