from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models.documento import Documento
from repositories.errores_bd import relanzar_integridad

RESTRICCION_SLUG = "documentos_slug_key"

CAMPOS_ACTUALIZABLES = [
    "title", "content", "summary", "status",
    "allow_published_edit", "updated_at", "published_at"
]


def buscar_por_id(document_id):
    with SessionLocal() as db:
        return db.get(Documento, document_id)


def buscar_por_slug(slug):
    with SessionLocal() as db:
        return db.query(Documento).filter(Documento.slug == slug).first()


def listar(status, content_type, limite, desplazamiento):
    with SessionLocal() as db:
        consulta = db.query(Documento)
        if status != "":
            consulta = consulta.filter(Documento.status == status)
        if content_type != "":
            consulta = consulta.filter(Documento.content_type == content_type)

        total = consulta.count()
    
        filas = (
            consulta
            .order_by(Documento.created_at, Documento.document_id)
            .limit(limite)
            .offset(desplazamiento)
            .all()
        )
        return filas, total


def crear(documento):
    with SessionLocal() as db:
        try:
            db.add(documento)
            db.commit()
        except IntegrityError as error:
            db.rollback()
            relanzar_integridad(error)


def actualizar(documento):
    valores = {campo: getattr(documento, campo) for campo in CAMPOS_ACTUALIZABLES}
    with SessionLocal() as db:
        filas = (
            db.query(Documento)
            .filter(Documento.document_id == documento.document_id)
            .update(valores)
        )
        db.commit()
        return filas > 0


def eliminar(document_id):
    with SessionLocal() as db:
        borrados = db.query(Documento).filter(Documento.document_id == document_id).delete()
        db.commit()
        return borrados > 0