from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models.section_template import SectionTemplate
from repositories.errores_bd import relanzar_integridad


def contar() -> int:
    with SessionLocal() as db:
        return db.query(SectionTemplate).count()


def listar() -> list[SectionTemplate]:
    with SessionLocal() as db:
        return db.query(SectionTemplate).order_by(SectionTemplate.name.asc()).all()


def buscar_por_id(template_id: str) -> SectionTemplate | None:
    with SessionLocal() as db:
        return db.get(SectionTemplate, template_id)


def crear(tpl: SectionTemplate) -> SectionTemplate:
    with SessionLocal() as db:
        try:
            db.add(tpl)
            db.commit()
            db.refresh(tpl)
            return tpl
        except IntegrityError as error:
            db.rollback()
            relanzar_integridad(error)
