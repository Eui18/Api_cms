from fastapi import APIRouter, Depends

from dependencias import exigir_rol
from services import metrics_client

router = APIRouter(
    prefix="/api/v1/projects",
    tags=["analytics"],
    dependencies=[Depends(exigir_rol)],
)


@router.get("/{project_id}/metrics")
def obtener_metricas(project_id: str):
    return metrics_client.obtener_metricas_proyecto(project_id)
