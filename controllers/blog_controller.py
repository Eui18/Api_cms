from fastapi import APIRouter, Depends, Response

from dependencias import exigir_autor, exigir_rol
from models.schemas import BlogPostCreateIn, BlogPostUpdateIn
from services import blog_service

router = APIRouter(
    prefix="/api/v1/blog",
    tags=["blog"],
    dependencies=[Depends(exigir_rol)],
)


@router.get("/posts")
def listar_publicaciones(status: str = "", category: str = ""):
    return {"items": blog_service.listar_publicaciones(status, category)}


@router.post("/posts", status_code=201)
def crear_publicacion(datos: BlogPostCreateIn, autor: str = Depends(exigir_autor)):
    return blog_service.crear_publicacion(datos, autor)


@router.get("/posts/{post_id}")
def obtener_publicacion(post_id: str):
    return blog_service.obtener_publicacion(post_id)


@router.patch("/posts/{post_id}")
def editar_publicacion(post_id: str, cambios: BlogPostUpdateIn):
    return blog_service.editar_publicacion(post_id, cambios)


@router.delete("/posts/{post_id}", status_code=204)
def eliminar_publicacion(post_id: str):
    blog_service.eliminar_publicacion(post_id)
    return Response(status_code=204)


@router.post("/preview")
def previsualizar_blog():
    return blog_service.previsualizar_blog()


@router.post("/posts/{post_id}/publish")
def publicar_publicacion(post_id: str):
    return blog_service.publicar_publicacion(post_id)
