from database import SessionLocal
from models.landing_section import LandingSection


def contar() -> int:
    with SessionLocal() as db:
        return db.query(LandingSection).count()


def listar(status: str = "") -> list[LandingSection]:
    with SessionLocal() as db:
        q = db.query(LandingSection)
        if status:
            q = q.filter(LandingSection.status == status)
        return q.order_by(LandingSection.order_index.asc(), LandingSection.created_at.asc()).all()


def buscar_por_id(section_id: str) -> LandingSection | None:
    with SessionLocal() as db:
        return db.get(LandingSection, section_id)


def crear(seccion: LandingSection) -> LandingSection:
    with SessionLocal() as db:
        db.add(seccion)
        db.commit()
        db.refresh(seccion)
        return seccion


def actualizar(seccion: LandingSection) -> bool:
    with SessionLocal() as db:
        existente = db.get(LandingSection, seccion.section_id)
        if existente is None:
            return False
        existente.title = seccion.title
        existente.subtitle = seccion.subtitle
        existente.content = seccion.content
        existente.order_index = seccion.order_index
        existente.status = seccion.status
        existente.build_status = seccion.build_status
        existente.build_error = seccion.build_error
        existente.updated_at = seccion.updated_at
        existente.published_at = seccion.published_at
        db.commit()
        return True


def marcar_todas_publicadas(published_at: str, build_status: str, build_error: str | None) -> None:
    with SessionLocal() as db:
        filas = db.query(LandingSection).all()
        for f in filas:
            if build_status == "BUILT":
                f.status = "PUBLICADO"
                f.published_at = published_at
            f.build_status = build_status
            f.build_error = build_error
            f.updated_at = published_at
        db.commit()


def eliminar(section_id: str) -> bool:
    with SessionLocal() as db:
        borrados = (
            db.query(LandingSection)
            .filter(LandingSection.section_id == section_id)
            .delete()
        )
        db.commit()
        return borrados > 0
