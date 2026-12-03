from fastapi import APIRouter, Depends, Response

from dependencias import exigir_rol
from models.schemas import LandingSectionCreateIn, LandingSectionUpdateIn
from services import landing_service

router = APIRouter(
    prefix="/api/v1/landing",
    tags=["landing"],
    dependencies=[Depends(exigir_rol)],
)


@router.get("/sections")
def listar_secciones(status: str = ""):
    return {"items": landing_service.listar_secciones(status)}


@router.post("/sections", status_code=201)
def crear_seccion(datos: LandingSectionCreateIn):
    return landing_service.crear_seccion(datos)


@router.patch("/sections/{section_id}")
def editar_seccion(section_id: str, cambios: LandingSectionUpdateIn):
    return landing_service.editar_seccion(section_id, cambios)


@router.delete("/sections/{section_id}", status_code=204)
def eliminar_seccion(section_id: str):
    landing_service.eliminar_seccion(section_id)
    return Response(status_code=204)


@router.post("/preview")
def previsualizar_landing():
    return landing_service.previsualizar_landing()


@router.post("/publish")
def publicar_landing():
    return landing_service.publicar_landing()
