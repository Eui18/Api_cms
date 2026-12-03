import uuid
from datetime import datetime, timezone

from errores import ErrorAPI, ErrorDuplicado
from models.blog_post import BlogPost
from models.schemas import BlogPostCreateIn, BlogPostUpdateIn
from repositories import blog_repository
from services import builder_client


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _serializar(p: BlogPost) -> dict:
    return {
        "post_id": p.post_id,
        "title": p.title,
        "slug": p.slug,
        "category": p.category,
        "summary": p.summary or "",
        "content": p.content or "",
        "image_url": p.image_url,
        "meta_title": p.meta_title,
        "meta_description": p.meta_description,
        "status": p.status,
        "author_id": p.author_id,
        "build_status": p.build_status or "NONE",
        "build_error": p.build_error,
        "created_at": p.created_at,
        "updated_at": p.updated_at,
        "published_at": p.published_at,
    }


def sembrar_publicaciones_iniciales() -> None:
    """Si la tabla está vacía, carga las 6 publicaciones reales de landing-Vio/landing/blog.html."""
    if blog_repository.contar() > 0:
        return

    ahora = _ahora()
    posts_iniciales = [
        ("Backend", "Qué es el backend y cómo se conecta con el frontend", "que-es-el-backend", "Qué hace el servidor, qué ve el usuario y cómo se comunican entre ellos."),
        ("Backend", "Qué es una API y cómo se usa", "que-es-una-api", "Para qué sirve, cómo se pide información y qué responde."),
        ("HTTP", "Cómo diferenciar GET de POST", "diferenciar-get-de-post", "Cuándo se usa cada uno y qué cambia entre pedir datos y enviarlos."),
        ("POO", "Cómo diferenciar una clase de un objeto", "clase-vs-objeto", "La idea de molde y copia, explicada con un ejemplo sencillo."),
        ("SQL", "Qué es SQL y cómo hacer tus primeras consultas", "que-es-sql", "Cómo se guardan los datos en tablas y cómo se piden con SELECT."),
        ("Estructuras de datos", "Cómo diferenciar una pila de una cola", "pila-vs-cola", "Qué estructura sale primero y en qué casos sirve cada una."),
    ]
    for cat, titulo, slug, desc in posts_iniciales:
        blog_repository.crear(
            BlogPost(
                post_id=str(uuid.uuid4()),
                title=titulo,
                slug=slug,
                category=cat,
                summary=desc,
                content=desc,
                status="PUBLICADO",
                author_id="admin",
                build_status="BUILT",
                created_at=ahora,
                updated_at=ahora,
                published_at=ahora,
            )
        )


def listar_publicaciones(status: str = "", category: str = "") -> list[dict]:
    return [_serializar(p) for p in blog_repository.listar(status, category)]


def obtener_publicacion(post_id: str) -> dict:
    post = blog_repository.buscar_por_id(post_id)
    if post is None:
        raise ErrorAPI(404, "La publicación no existe.")
    return _serializar(post)


def crear_publicacion(datos: BlogPostCreateIn, autor: str) -> dict:
    if blog_repository.buscar_por_slug(datos.slug) is not None:
        raise ErrorAPI(409, "Ya existe una publicación con ese identificador (slug).")

    ahora = _ahora()
    nuevo = BlogPost(
        post_id=str(uuid.uuid4()),
        title=datos.title.strip(),
        slug=datos.slug,
        category=datos.category.strip(),
        summary=datos.summary.strip(),
        content=datos.content.strip(),
        image_url=datos.image_url.strip() if datos.image_url else None,
        meta_title=datos.meta_title.strip() if datos.meta_title else None,
        meta_description=datos.meta_description.strip() if datos.meta_description else None,
        status="BORRADOR",
        author_id=autor,
        build_status="NONE",
        created_at=ahora,
        updated_at=ahora,
    )
    try:
        return _serializar(blog_repository.crear(nuevo))
    except ErrorDuplicado as exc:
        raise ErrorAPI(409, "Ya existe una publicación con ese identificador (slug).") from exc


def editar_publicacion(post_id: str, cambios: BlogPostUpdateIn) -> dict:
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
        post.image_url = cambios.image_url.strip() if cambios.image_url else None
    if "meta_title" in enviados:
        post.meta_title = cambios.meta_title.strip() if cambios.meta_title else None
    if "meta_description" in enviados:
        post.meta_description = cambios.meta_description.strip() if cambios.meta_description else None

    post.status = "BORRADOR"
    post.updated_at = _ahora()
    blog_repository.actualizar(post)
    return _serializar(post)


def eliminar_publicacion(post_id: str) -> None:
    post = blog_repository.buscar_por_id(post_id)
    if post is None:
        raise ErrorAPI(404, "La publicación no existe.")
    if post.status == "PUBLICADO":
        raise ErrorAPI(409, "No se puede eliminar una publicación que está publicada.")
    blog_repository.eliminar(post_id)


def previsualizar_blog() -> dict:
    posts = [_serializar(p) for p in blog_repository.listar()]
    return builder_client.previsualizar_blog(posts)


def publicar_publicacion(post_id: str) -> dict:
    post = blog_repository.buscar_por_id(post_id)
    if post is None:
        raise ErrorAPI(404, "La publicación no existe.")

    if not post.title.strip() or not post.content.strip():
        raise ErrorAPI(422, "La publicación necesita título y contenido antes de publicarse.")

    # Construir la lista de todas las publicaciones publicadas + esta publicación
    publicadas = [
        _serializar(p)
        for p in blog_repository.listar(status="PUBLICADO")
        if p.post_id != post_id
    ]
    candidata = _serializar(post)
    candidata["status"] = "PUBLICADO"
    todas_para_blog = [candidata, *publicadas]

    ahora = _ahora()
    try:
        resultado = builder_client.publicar_blog(todas_para_blog)
    except ErrorAPI as exc:
        post.build_status = "FAILED"
        post.build_error = exc.mensaje
        post.updated_at = ahora
        blog_repository.actualizar(post)
        raise

    post.status = "PUBLICADO"
    post.published_at = ahora
    post.updated_at = ahora
    post.build_status = "BUILT"
    post.build_error = None
    blog_repository.actualizar(post)

    return {
        "post_id": post.post_id,
        "status": post.status,
        "published_at": post.published_at,
        **resultado,
    }

def listar_publicaciones_publicas() -> list[dict]:
    """Devuelve únicamente las publicaciones publicadas."""
    return [
        _serializar(post)
        for post in blog_repository.listar(status="PUBLICADO")
    ]


def obtener_publicacion_por_slug(slug: str) -> dict | None:
    """Busca una publicación por slug y evita exponer borradores."""
    post = blog_repository.buscar_por_slug(slug)

    if post is None or post.status != "PUBLICADO":
        return None

    return _serializar(post)