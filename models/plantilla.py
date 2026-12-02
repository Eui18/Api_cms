from sqlalchemy import Column, String, Boolean, JSON
from database import Base

class Plantilla(Base):
    __tablename__ = "plantillas"

    template_id = Column(String, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    target_type = Column(String, nullable=False)
    allow_published_edit = Column(Boolean, default=False)
    sections = Column(JSON)
    created_at = Column(String)