from fastapi import APIRouter, Depends, Response
from dependencias import exigir_autor, exigir_clave_idempotencia, exigir_rol
from models.schemas import DocumentoIn, DocumentoUpdate
from services import documento_service

router = APIRouter(tags=["documents"], dependencies=[Depends(exigir_rol)])


@router.post("/api/v1/documents", status_code=201)
def crear_documento(
    datos: DocumentoIn,
    clave: str = Depends(exigir_clave_idempotencia),
    autor: str = Depends(exigir_autor)
):
    return documento_service.crear_documento(datos, autor, clave)


@router.get("/api/v1/documents")
def listar_documentos(status: str = "", content_type: str = "", page: int = 1):
    return documento_service.listar_documentos(status, content_type, page)


@router.get("/api/v1/documents/{document_id}")
def obtener_documento(document_id: str):
    return documento_service.obtener_documento(document_id)


@router.patch("/api/v1/documents/{document_id}")
def editar_documento(
    document_id: str,
    cambios: DocumentoUpdate,
    rol: str = Depends(exigir_rol),
    autor: str = Depends(exigir_autor)
):
    return documento_service.editar_documento(document_id, cambios, rol, autor)


@router.post("/api/v1/documents/{document_id}/publish")
def publicar_documento(
    document_id: str,
    rol: str = Depends(exigir_rol),
    autor: str = Depends(exigir_autor)
):
    return documento_service.publicar_documento(document_id, rol, autor)


@router.delete("/api/v1/documents/{document_id}", status_code=204)
def eliminar_documento(
    document_id: str,
    rol: str = Depends(exigir_rol),
    autor: str = Depends(exigir_autor)
):
    documento_service.eliminar_documento(document_id, rol, autor)
    return Response(status_code=204)