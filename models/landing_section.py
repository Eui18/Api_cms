from sqlalchemy import JSON, Column, Integer, String, Text

from database import Base


class LandingSection(Base):
    """Sección administrable de la landing page existente (landing-Vio)."""

    __tablename__ = "landing_sections"

    section_id = Column(String(36), primary_key=True)
    section_type = Column(String(40), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    subtitle = Column(String(300), nullable=False, default="")
    content = Column(JSON, nullable=False, default=dict)
    template_id = Column(String(64), nullable=True)
    order_index = Column(Integer, nullable=False, default=0, index=True)
    status = Column(String(20), nullable=False, default="BORRADOR", index=True)
    build_status = Column(String(20), nullable=False, default="NONE")
    build_error = Column(Text, nullable=True)
    created_at = Column(String(40), nullable=False)
    updated_at = Column(String(40), nullable=False)
    published_at = Column(String(40), nullable=True)
