from sqlalchemy import Column, String, Boolean, Text, ForeignKey
from database import Base


class Documento(Base):
    __tablename__ = "documentos"

    document_id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    slug = Column(String, nullable=False, unique=True)
    content_type = Column(String, nullable=False)
    status = Column(String, nullable=False)
    template_id = Column(String, ForeignKey("plantillas.template_id"), nullable=False)
    content = Column(Text)
    summary = Column(Text)
    author_id = Column(String)
    allow_published_edit = Column(Boolean)
    created_at = Column(String)
    updated_at = Column(String)
    published_at = Column(String)