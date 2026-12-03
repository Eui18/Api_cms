from fastapi import APIRouter, Depends

from dependencias import exigir_rol
from models.schemas import SectionTemplateCreateIn
from services import template_service

router = APIRouter(
    prefix="/api/v1/templates",
    tags=["templates"],
    dependencies=[Depends(exigir_rol)],
)


@router.get("")
def listar_plantillas():
    return {"items": template_service.listar_plantillas()}


@router.get("/{template_id}")
def obtener_plantilla(template_id: str):
    return template_service.obtener_plantilla(template_id)


@router.post("", status_code=201)
def crear_plantilla(datos: SectionTemplateCreateIn):
    return template_service.crear_plantilla(datos)
