from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models.admin_user import AdminUser, RevokedToken
from repositories.errores_bd import relanzar_integridad


def contar_usuarios() -> int:
    with SessionLocal() as db:
        return db.query(AdminUser).count()


def buscar_por_username(username: str) -> AdminUser | None:
    with SessionLocal() as db:
        return db.query(AdminUser).filter(AdminUser.username == username).first()


def buscar_por_id(user_id: str) -> AdminUser | None:
    with SessionLocal() as db:
        return db.get(AdminUser, user_id)


def listar_usuarios() -> list[AdminUser]:
    with SessionLocal() as db:
        return db.query(AdminUser).order_by(AdminUser.created_at).all()


def crear_usuario(usuario: AdminUser) -> None:
    with SessionLocal() as db:
        try:
            db.add(usuario)
            db.commit()
        except IntegrityError as error:
            db.rollback()
            relanzar_integridad(error)


def revocar_token(jti: str, revoked_at: str, expires_at: int) -> None:
    with SessionLocal() as db:
        if db.get(RevokedToken, jti) is None:
            db.add(RevokedToken(jti=jti, revoked_at=revoked_at, expires_at=expires_at))
            db.commit()


def token_revocado(jti: str) -> bool:
    with SessionLocal() as db:
        return db.get(RevokedToken, jti) is not None
