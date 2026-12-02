import uuid
from datetime import datetime, timezone

from errores import ErrorAPI
from models.plantilla import Plantilla
from models.schemas import TIPOS_CONTENIDO
from paginacion import cortar_pagina, validar_pagina
from repositories import plantilla_repository


def buscar_plantilla(template_id):
    return plantilla_repository.buscar_por_id(template_id)


def armar_respuesta(p):
    return {
        "template_id": p.template_id,
        "name": p.name,
        "target_type": p.target_type,
        "allow_published_edit": p.allow_published_edit,
        "sections": p.sections,
        "created_at": p.created_at
    }


def crear_plantilla(datos):
   
    if plantilla_repository.buscar_por_nombre(datos.name) is not None:
        raise ErrorAPI(409, "Ya existe una plantilla con ese name")

    nueva = Plantilla(
        template_id=str(uuid.uuid4()),
        name=datos.name,
        target_type=datos.target_type,
        allow_published_edit=datos.allow_published_edit,
        sections=datos.sections,
        created_at=datetime.now(timezone.utc).isoformat()
    )
    plantilla_repository.guardar(nueva)
    return armar_respuesta(nueva)


def listar_plantillas(target_type, page):
    if target_type != "" and target_type not in TIPOS_CONTENIDO:
        raise ErrorAPI(400, "target_type debe ser BLOG o LANDING")

    validar_pagina(page)

    plantillas = [armar_respuesta(p) for p in plantilla_repository.listar(target_type)]
    return cortar_pagina(plantillas, page)