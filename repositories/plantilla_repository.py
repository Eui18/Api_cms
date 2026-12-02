from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models.plantilla import Plantilla
from repositories.errores_bd import relanzar_integridad

RESTRICCION_NOMBRE = "plantillas_name_key"

def buscar_por_id(template_id):
    with SessionLocal() as db:
        return db.get(Plantilla, template_id)

def buscar_por_nombre(name):
    with SessionLocal() as db:
        return db.query(Plantilla).filter(Plantilla.name == name).first()

def listar(target_type, limite, desplazamiento):
    with SessionLocal() as db:
        consulta = db.query(Plantilla)
        if target_type != "":
            consulta = consulta.filter(Plantilla.target_type == target_type)

        total = consulta.count()
        filas = (
            consulta
            .order_by(Plantilla.created_at, Plantilla.template_id)
            .limit(limite)
            .offset(desplazamiento)
            .all()
        )
        return filas, total

def crear(plantilla):
    with SessionLocal() as db:
        try:
            db.add(plantilla)
            db.commit()
        except IntegrityError as error:
            db.rollback()
            relanzar_integridad(error)