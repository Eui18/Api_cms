import html
import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse

from errores import ErrorAPI, ErrorDuplicado
from models.blog_post import BlogPost
from models.schemas import BlogPostCreateIn, BlogPostUpdateIn
from repositories import blog_repository


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _serializar(post: BlogPost) -> dict:
    return {
        "post_id": post.post_id,
        "title": post.title,
        "slug": post.slug,
        "category": post.category,
        "summary": post.summary or "",
        "content": post.content or "",
        "image_url": post.image_url,
        "meta_title": post.meta_title,
        "meta_description": post.meta_description,
        "status": post.status,
        "author_id": post.author_id,
        "build_status": post.build_status or "NONE",
        "build_error": post.build_error,
        "created_at": post.created_at,
        "updated_at": post.updated_at,
        "published_at": post.published_at,
    }


def listar_publicaciones(status: str = "", category: str = "") -> list[dict]:
    return [
        _serializar(post)
        for post in blog_repository.listar(status, category)
    ]


def obtener_publicacion(post_id: str) -> dict:
    post = blog_repository.buscar_por_id(post_id)

    if post is None:
        raise ErrorAPI(404, "La publicación no existe.")

    return _serializar(post)


def crear_publicacion(datos: BlogPostCreateIn, autor: str) -> dict:
    if blog_repository.buscar_por_slug(datos.slug) is not None:
        raise ErrorAPI(
            409,
            "Ya existe una publicación con ese identificador (slug).",
        )

    ahora = _ahora()

    nueva = BlogPost(
        post_id=str(uuid.uuid4()),
        title=datos.title.strip(),
        slug=datos.slug,
        category=datos.category.strip(),
        summary=datos.summary.strip(),
        content=datos.content.strip(),
        image_url=datos.image_url.strip() if datos.image_url else None,
        meta_title=datos.meta_title.strip() if datos.meta_title else None,
        meta_description=(
            datos.meta_description.strip()
            if datos.meta_description
            else None
        ),
        status="BORRADOR",
        author_id=autor,
        build_status="NONE",
        build_error=None,
        created_at=ahora,
        updated_at=ahora,
    )

    try:
        return _serializar(blog_repository.crear(nueva))
    except ErrorDuplicado as exc:
        raise ErrorAPI(
            409,
            "Ya existe una publicación con ese identificador (slug).",
        ) from exc


def editar_publicacion(
    post_id: str,
    cambios: BlogPostUpdateIn,
) -> dict:
    post = blog_repository.buscar_por_id(post_id)

    if post is None:
        raise ErrorAPI(404, "La publicación no existe.")

    enviados = cambios.model_fields_set

    if "title" in enviados and cambios.title is not None:
        post.title = cambios.title.strip()

    if "category" in enviados and cambios.category is not None:
        post.category = cambios.category.strip()

    if "summary" in enviados and cambios.summary is not None:
        post.summary = cambios.summary.strip()

    if "content" in enviados and cambios.content is not None:
        post.content = cambios.content.strip()

    if "image_url" in enviados:
        post.image_url = (
            cambios.image_url.strip()
            if cambios.image_url
            else None
        )

    if "meta_title" in enviados:
        post.meta_title = (
            cambios.meta_title.strip()
            if cambios.meta_title
            else None
        )

    if "meta_description" in enviados:
        post.meta_description = (
            cambios.meta_description.strip()
            if cambios.meta_description
            else None
        )

    # Todo cambio editorial vuelve la publicación a borrador.
    post.status = "BORRADOR"
    post.build_status = "NONE"
    post.build_error = None
    post.updated_at = _ahora()

    blog_repository.actualizar(post)

    return _serializar(post)


def eliminar_publicacion(post_id: str) -> None:
    post = blog_repository.buscar_por_id(post_id)

    if post is None:
        raise ErrorAPI(404, "La publicación no existe.")

    if post.status == "PUBLICADO":
        raise ErrorAPI(
            409,
            "No se puede eliminar una publicación que está publicada.",
        )

    blog_repository.eliminar(post_id)


def _url_imagen_segura(url: str | None) -> str | None:
    if not url:
        return None

    url = url.strip()
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None

    return url


def previsualizar_blog(post_id: str | None = None) -> dict:
    if post_id is not None:
        post = blog_repository.buscar_por_id(post_id)
        if post is None:
            raise ErrorAPI(404, "La publicación no existe.")
        posts = [post]
    else:
        posts = blog_repository.listar()

    cards_html = "".join(
        f"""
        <article class="card">
          <div class="meta">
            <span class="badge">{html.escape(p.category or "General")}</span>
            <span class="status">{html.escape(p.status)}</span>
          </div>
          <h2>{html.escape(p.title)}</h2>
          <p class="summary">{html.escape(p.summary or "")}</p>
          <div class="content">{html.escape(p.content or "")}</div>
        </article>
        """
        for p in posts
    )
    empty_html = '<p class="empty">Aún no hay publicaciones registradas.</p>'
    preview_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Vista previa del Blog</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; background: #fdfbf7; color: #263128; margin: 0; padding: 24px; }}
  .wrap {{ max-width: 820px; margin: 0 auto; }}
  h1 {{ font-size: 1.75rem; margin-bottom: 1rem; }}
  .card {{ background: #fff; border: 1px solid #e7dfd5; border-radius: 16px; padding: 20px; margin-bottom: 16px; }}
  .meta {{ display: flex; gap: 8px; margin-bottom: 8px; font-size: 0.75rem; }}
  .badge {{ background: #ede9fe; color: #4c1d95; padding: 2px 10px; border-radius: 999px; font-weight: 600; }}
  .status {{ background: #f3f4f6; color: #374151; padding: 2px 10px; border-radius: 999px; }}
  h2 {{ margin: 0 0 8px; font-size: 1.25rem; }}
  .summary {{ color: #4b5563; margin: 0 0 12px; }}
  .content {{ white-space: pre-wrap; font-size: 0.92rem; line-height: 1.6; color: #1f2937; }}
  .empty {{ color: #6b7280; }}
</style>
</head>
<body>
  <main class="wrap">
    <h1>Vista previa editorial del Blog</h1>
    {cards_html if posts else empty_html}
  </main>
</body>
</html>"""

    return {
        "project": "blog",
        "html": preview_html,
    }


def publicar_publicacion(post_id: str) -> dict:
    post = blog_repository.buscar_por_id(post_id)

    if post is None:
        raise ErrorAPI(404, "La publicación no existe.")

    if not post.title.strip() or not post.content.strip():
        raise ErrorAPI(
            422,
            "La publicación necesita título y contenido antes de publicarse.",
        )

    ahora = _ahora()

    # CMS Core es responsable del estado editorial.
    # Blog-Vio consultará las publicaciones con estado PUBLICADO.
    post.status = "PUBLICADO"
    post.published_at = ahora
    post.updated_at = ahora
    post.build_status = "NONE"
    post.build_error = None

    blog_repository.actualizar(post)

    return {
        "post_id": post.post_id,
        "status": post.status,
        "published_at": post.published_at,
        "message": "La publicación se publicó correctamente.",
    }


def listar_publicaciones_publicas() -> list[dict]:
    """Devuelve exclusivamente publicaciones publicadas."""
    return [
        _serializar(post)
        for post in blog_repository.listar(status="PUBLICADO")
    ]


def obtener_publicacion_por_slug(slug: str) -> dict | None:
    """Busca una publicación publicada por su slug."""
    post = blog_repository.buscar_por_slug(slug)

    if post is None or post.status != "PUBLICADO":
        return None

    return _serializar(post)