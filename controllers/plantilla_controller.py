from fastapi import APIRouter, Depends
from dependencias import exigir_rol
from models.schemas import PlantillaIn
from services import plantilla_service

router = APIRouter(tags=["templates"], dependencies=[Depends(exigir_rol)])


@router.post("/api/v1/templates", status_code=201)
def crear_plantilla(datos: PlantillaIn):
    return plantilla_service.crear_plantilla(datos)


@router.get("/api/v1/templates")
def listar_plantillas(target_type: str = "", page: int = 1):
    return plantilla_service.listar_plantillas(target_type, page)