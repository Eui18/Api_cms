from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models.blog_post import BlogPost
from repositories.errores_bd import relanzar_integridad


def contar() -> int:
    with SessionLocal() as db:
        return db.query(BlogPost).count()


def listar(status: str = "", category: str = "") -> list[BlogPost]:
    with SessionLocal() as db:
        q = db.query(BlogPost)
        if status:
            q = q.filter(BlogPost.status == status)
        if category:
            q = q.filter(BlogPost.category == category)
        return q.order_by(BlogPost.created_at.desc()).all()


def buscar_por_id(post_id: str) -> BlogPost | None:
    with SessionLocal() as db:
        return db.get(BlogPost, post_id)


def buscar_por_slug(slug: str) -> BlogPost | None:
    with SessionLocal() as db:
        return db.query(BlogPost).filter(BlogPost.slug == slug).first()


def crear(post: BlogPost) -> BlogPost:
    with SessionLocal() as db:
        try:
            db.add(post)
            db.commit()
            db.refresh(post)
            return post
        except IntegrityError as error:
            db.rollback()
            relanzar_integridad(error)


def actualizar(post: BlogPost) -> bool:
    with SessionLocal() as db:
        existente = db.get(BlogPost, post.post_id)
        if existente is None:
            return False
        existente.title = post.title
        existente.category = post.category
        existente.summary = post.summary
        existente.content = post.content
        existente.image_url = post.image_url
        existente.meta_title = post.meta_title
        existente.meta_description = post.meta_description
        existente.status = post.status
        existente.build_status = post.build_status
        existente.build_error = post.build_error
        existente.updated_at = post.updated_at
        existente.published_at = post.published_at
        db.commit()
        return True


def eliminar(post_id: str) -> bool:
    with SessionLocal() as db:
        borrados = db.query(BlogPost).filter(BlogPost.post_id == post_id).delete()
        db.commit()
        return borrados > 0
