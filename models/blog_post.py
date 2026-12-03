from sqlalchemy import Column, String, Text

from database import Base


class BlogPost(Base):
    """Publicación del blog existente (landing-Vio/landing/blog.html)."""

    __tablename__ = "blog_posts"

    post_id = Column(String(36), primary_key=True)
    title = Column(String(150), nullable=False)
    slug = Column(String(120), nullable=False, unique=True, index=True)
    category = Column(String(60), nullable=False, index=True)
    summary = Column(String(400), nullable=False, default="")
    content = Column(Text, nullable=False, default="")
    image_url = Column(String(500), nullable=True)
    meta_title = Column(String(160), nullable=True)
    meta_description = Column(String(300), nullable=True)
    status = Column(String(20), nullable=False, default="BORRADOR", index=True)
    author_id = Column(String(80), nullable=False)
    build_status = Column(String(20), nullable=False, default="NONE")
    build_error = Column(Text, nullable=True)
    created_at = Column(String(40), nullable=False)
    updated_at = Column(String(40), nullable=False)
    published_at = Column(String(40), nullable=True)
