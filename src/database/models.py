from typing import Any, Optional
from sqlalchemy.orm import Mapped,mapped_column,relationship,DeclarativeBase
from sqlalchemy import ARRAY, JSON, Float, ForeignKey, String,Integer , DateTime, Text 
from datetime import datetime , timezone
from pgvector.sqlalchemy import VECTOR
from dotenv import load_dotenv

load_dotenv()


class Base(DeclarativeBase):
    pass

class Metrics(Base):
    __tablename__ = "metrics"

    id: Mapped[int] = mapped_column(Integer,primary_key=True)
    call_type : Mapped[str] = mapped_column(String(50))
    prompt_tokens : Mapped[int] = mapped_column(Integer)
    completion_tokens : Mapped[int] = mapped_column(Integer)
    cost_per_call : Mapped[int] = mapped_column(Float,default=0,nullable=True)
    latency_ms : Mapped[int] = mapped_column(Integer)
    created_at : Mapped[datetime]= mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))

class Images(Base):
    __tablename__ = "images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    upload_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # 1-to-1 with Tag, 1-to-Many with Posts
    tag: Mapped[Optional["Tag"]] = relationship(
        back_populates="image",
        uselist=False,
        cascade="all, delete-orphan",
    )
    posts: Mapped[list["Posts"]] = relationship(back_populates="image")

    def __repr__(self) -> str:
        return f"<Images(id={self.id!r}, location={self.location!r}, upload_date={self.upload_date!r})>"


class Tag(Base):
    __tablename__ = "tag"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    image_id: Mapped[int] = mapped_column(
        ForeignKey("images.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    subject: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    attributes: Mapped[list[Any]] = mapped_column(JSON, nullable=False, default=list)
    caption: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="active",
        index=True,
    )  # 'active' (>= 0.50) or 'flagged' (< 0.50)
    # 1-to-1 back to Images
    image: Mapped["Images"] = relationship(back_populates="tag")
    embedding:Mapped[Optional["Embedding"]] = relationship(back_populates="tag",uselist=False)
    def __repr__(self) -> str:
        return (
            f"<Tag(id={self.id!r}, image_id={self.image_id!r}, "
            f"subject={self.subject!r}, confidence={self.confidence!r}, status={self.status!r})>"
        )
    

class Posts(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    suggsted_images_id:  Mapped[list[int]]= mapped_column(ARRAY(Integer), nullable=True)
    aproved_image_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("images.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Many-to-1 back to Images
    image: Mapped[Optional["Images"]] = relationship(back_populates="posts")
    embedding  : Mapped[Optional["PostEmbedding"]]= relationship(back_populates="posts",uselist=False)
    def __repr__(self) -> str:
        preview = (self.content[:30] + "...") if self.content and len(self.content) > 30 else self.content
        return f"<Posts(id={self.id!r}, image_id={self.image_id!r}, content={preview!r})>"


class Embedding(Base):

    __tablename__ = "embedding"

    id : Mapped[int] = mapped_column(Integer,primary_key=True)
    tag_id: Mapped[int] = mapped_column(ForeignKey("tag.id",ondelete="CASCADE"),unique=True,nullable=False)
    embedding: Mapped[list[float]] = mapped_column(VECTOR(3072),nullable=False)
    meta : Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    tag:Mapped["Tag"] = relationship(back_populates="embedding")

class PostEmbedding(Base):

    __tablename__ = "post_embedding"

    id : Mapped[int] = mapped_column(Integer,primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id",ondelete="CASCADE"),unique=True,nullable=False)
    embedding: Mapped[list[float]] = mapped_column(VECTOR(3072),nullable=False)
    meta : Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    posts:Mapped["Posts"] = relationship(back_populates="embedding",uselist=False)
