from fastapi import APIRouter

from errores import ErrorAPI
from services import blog_service

router = APIRouter(
    prefix="/api/v1/public/blog",
    tags=["public-blog"],
)


@router.get("/posts")
def listar_publicaciones_publicas():
    return {"items": blog_service.listar_publicaciones_publicas()}


@router.get("/posts/{slug}")
def obtener_publicacion_publica(slug: str):
    publicacion = blog_service.obtener_publicacion_por_slug(slug)

    if publicacion is None:
        raise ErrorAPI(404, "La publicación no existe.")

    return publicacion