import uuid
from datetime import datetime, timezone

import database
from errores import ErrorAPI, ErrorDuplicado
from models.documento import Documento
from models.schemas import TIPOS_CONTENIDO
from paginacion import TAMANO_PAGINA, armar_pagina, calcular_desplazamiento, validar_pagina
from repositories import documento_repository
from services import plantilla_service

ESTADOS_VALIDOS = ("BORRADOR", "PUBLICADO")

def ahora():
    return datetime.now(timezone.utc).isoformat()


def avisar_builder(document_id):
    print("Builder: construir el sitio por el documento", document_id)


def armar_respuesta(d):
    return {
        "document_id": d.document_id,
        "title": d.title,
        "slug": d.slug,
        "content_type": d.content_type,
        "status": d.status,
        "template_id": d.template_id,
        "content": d.content,
        "summary": d.summary,
        "updated_at": d.updated_at,
        "published_at": d.published_at
    }


def armar_resumen(d):
    return {
        "document_id": d.document_id,
        "title": d.title,
        "slug": d.slug,
        "content_type": d.content_type,
        "status": d.status,
        "published_at": d.published_at
    }


def armar_huella(datos):
    return {
        "title": datos.title,
        "slug": datos.slug,
        "content_type": datos.content_type,
        "template_id": datos.template_id,
        "content": datos.content,
        "summary": datos.summary
    }


def buscar_o_fallar(document_id):
    documento = documento_repository.buscar_por_id(document_id)
    if documento is None:
        raise ErrorAPI(404, "El documento no existe")
    return documento


def verificar_permiso(documento, rol, autor):
    if rol != "admin" and documento.author_id != autor:
        raise ErrorAPI(403, "No eres el autor ni administrador")


def guardar_cambios(documento):
    if not documento_repository.actualizar(documento):
        raise ErrorAPI(404, "El documento no existe")

def crear_documento(datos, autor, clave):
    with database.candado_claves:
        return crear_documento_sin_candado(datos, autor, clave)

def crear_documento_sin_candado(datos, autor, clave):
   
    huella = armar_huella(datos)

    guardada = database.claves_usadas.get(clave)
    if guardada is not None:
        if guardada["autor"] == autor and guardada["huella"] == huella:
            return guardada["respuesta"]
        raise ErrorAPI(422, "Esta Idempotency-Key ya se usó con otro autor o con otros datos")

    plantilla = plantilla_service.buscar_plantilla(datos.template_id)
    if plantilla is None:
        raise ErrorAPI(422, "template_id no existe")

    if plantilla.target_type != datos.content_type:
        raise ErrorAPI(422, "La plantilla no es del mismo tipo que el documento")

    if documento_repository.buscar_por_slug(datos.slug) is not None:
        raise ErrorAPI(409, "El slug ya existe")

    momento = ahora()
    nuevo = Documento(
        document_id=str(uuid.uuid4()),
        title=datos.title,
        slug=datos.slug,
        content_type=datos.content_type,
        status="BORRADOR",
        template_id=datos.template_id,
        content=datos.content,
        summary=datos.summary,
        author_id=autor,
        allow_published_edit=None,
        created_at=momento,
        updated_at=momento,
        published_at=None
    )
    try:
        documento_repository.crear(nuevo)
    except ErrorDuplicado as error:
        if error.restriccion != documento_repository.RESTRICCION_SLUG:
            raise
        raise ErrorAPI(409, "El slug ya existe") from error

    respuesta = {
        "document_id": nuevo.document_id,
        "status": nuevo.status,
        "slug": nuevo.slug,
        "template_id": nuevo.template_id,
        "updated_at": nuevo.updated_at
    }
    database.claves_usadas[clave] = {
        "autor": autor,
        "huella": huella,
        "respuesta": respuesta
    }
    return respuesta


def listar_documentos(status, content_type, page):
    if status != "" and status not in ESTADOS_VALIDOS:
        raise ErrorAPI(400, "status debe ser BORRADOR o PUBLICADO")

    if content_type != "" and content_type not in TIPOS_CONTENIDO:
        raise ErrorAPI(400, "content_type debe ser BLOG o LANDING")

    validar_pagina(page)

    filas, total = documento_repository.listar(
        status, content_type, TAMANO_PAGINA, calcular_desplazamiento(page)
    )
    return armar_pagina([armar_resumen(d) for d in filas], page, total)


def obtener_documento(document_id):
    return armar_respuesta(buscar_o_fallar(document_id))


def editar_documento(document_id, cambios, rol, autor):
    documento = buscar_o_fallar(document_id)
    verificar_permiso(documento, rol, autor)

    if documento.status == "PUBLICADO" and not documento.allow_published_edit:
        raise ErrorAPI(409, "Este documento publicado no se puede editar")

    enviados = cambios.model_fields_set

    if "slug" in enviados and cambios.slug != documento.slug:
        raise ErrorAPI(422, "slug, content_type y template_id no se pueden cambiar")
    if "content_type" in enviados and cambios.content_type != documento.content_type:
        raise ErrorAPI(422, "slug, content_type y template_id no se pueden cambiar")
    if "template_id" in enviados and cambios.template_id != documento.template_id:
        raise ErrorAPI(422, "slug, content_type y template_id no se pueden cambiar")

    if "title" in enviados:
        documento.title = cambios.title
    if "content" in enviados:
        documento.content = cambios.content
    if "summary" in enviados:
        documento.summary = cambios.summary
    documento.updated_at = ahora()

    guardar_cambios(documento)

    reconstruir = documento.status == "PUBLICADO"
    if reconstruir:
        avisar_builder(document_id)

    return {
        "document_id": document_id,
        "status": documento.status,
        "updated_at": documento.updated_at,
        "recompilation_triggered": reconstruir
    }


def publicar_documento(document_id, rol, autor):
    documento = buscar_o_fallar(document_id)
    verificar_permiso(documento, rol, autor)

    if documento.status != "BORRADOR":
        raise ErrorAPI(409, "Solo un BORRADOR se puede publicar")

    if documento.title.strip() == "" or (documento.content or "").strip() == "":
        raise ErrorAPI(422, "No se puede publicar con title o content vacío")

    plantilla = plantilla_service.buscar_plantilla(documento.template_id)
    if plantilla is None:
        raise ErrorAPI(422, "La plantilla del documento ya no existe")
    documento.allow_published_edit = plantilla.allow_published_edit

    momento = ahora()
    documento.status = "PUBLICADO"
    documento.published_at = momento
    documento.updated_at = momento

    guardar_cambios(documento)
    avisar_builder(document_id)

    return {
        "document_id": document_id,
        "status": documento.status,
        "published_at": documento.published_at
    }


def eliminar_documento(document_id, rol, autor):
    documento = buscar_o_fallar(document_id)
    verificar_permiso(documento, rol, autor)

    if documento.status == "PUBLICADO":
        raise ErrorAPI(409, "Un documento publicado no se puede eliminar")

    eliminado = documento_repository.eliminar(document_id)
    if not eliminado:
        raise ErrorAPI(404, "El documento no existe")