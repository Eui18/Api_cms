from sqlalchemy import JSON, Column, String, Text

from database import Base


class SectionTemplate(Base):
    """Plantilla reutilizable de sección para agregar a la landing existente."""

    __tablename__ = "section_templates"

    template_id = Column(String(64), primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    section_type = Column(String(40), nullable=False, index=True)
    description = Column(String(300), nullable=False, default="")
    default_content = Column(JSON, nullable=False, default=dict)
    preview_html = Column(Text, nullable=False, default="")
    created_at = Column(String(40), nullable=False)
