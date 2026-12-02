import uuid
from datetime import datetime, timezone

from errores import ErrorAPI, ErrorDuplicado
from models.plantilla import Plantilla
from models.schemas import TIPOS_CONTENIDO
from paginacion import TAMANO_PAGINA, armar_pagina, calcular_desplazamiento, validar_pagina
from repositories import plantilla_repository

PLANTILLAS_INICIALES = [
    {
        "template_id": "tpl-blog-01",
        "name": "Blog personal",
        "target_type": "BLOG",
        "allow_published_edit": False,
        "sections": ["inicio", "entradas", "acerca"]
    },
    {
        "template_id": "tpl-landing-01",
        "name": "Landing profesional",
        "target_type": "LANDING",
        "allow_published_edit": True,
        "sections": ["sobre-mi", "proyectos", "contacto"]
    }
]


def ahora():
    return datetime.now(timezone.utc).isoformat()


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
        created_at=ahora()
    )
    try:
        plantilla_repository.crear(nueva)
    except ErrorDuplicado as error:
        if error.restriccion != plantilla_repository.RESTRICCION_NOMBRE:
            raise
        raise ErrorAPI(409, "Ya existe una plantilla con ese name") from error
    return armar_respuesta(nueva)


def listar_plantillas(target_type, page):
    if target_type != "" and target_type not in TIPOS_CONTENIDO:
        raise ErrorAPI(400, "target_type debe ser BLOG o LANDING")

    validar_pagina(page)

    filas, total = plantilla_repository.listar(
        target_type, TAMANO_PAGINA, calcular_desplazamiento(page)
    )
    return armar_pagina([armar_respuesta(p) for p in filas], page, total)


def crear_plantillas_iniciales():
    for datos in PLANTILLAS_INICIALES:
        if plantilla_repository.buscar_por_id(datos["template_id"]) is not None:
            continue
        try:
            plantilla_repository.crear(Plantilla(created_at=ahora(), **datos))
        except ErrorDuplicado:
            pass