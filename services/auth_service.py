import uuid
from datetime import datetime, timezone

import config
import seguridad
from errores import ErrorAPI, ErrorDuplicado
from models.admin_user import AdminUser
from repositories import auth_repository


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _resumen_usuario(u: AdminUser) -> dict:
    return {
        "user_id": u.user_id,
        "username": u.username,
        "role": u.role,
        "is_active": u.is_active,
        "created_at": u.created_at,
    }


def inicializar_admin_por_defecto() -> None:
    """Si no hay usuarios y existen credenciales bootstrap en .env, crea el admin inicial."""
    if auth_repository.contar_usuarios() > 0:
        return
    if not config.ADMIN_BOOTSTRAP_USERNAME or not config.ADMIN_BOOTSTRAP_PASSWORD:
        return

    nuevo = AdminUser(
        user_id=str(uuid.uuid4()),
        username=config.ADMIN_BOOTSTRAP_USERNAME,
        password_hash=seguridad.hash_password(config.ADMIN_BOOTSTRAP_PASSWORD),
        role="admin",
        is_active=True,
        created_at=_ahora(),
    )
    auth_repository.crear_usuario(nuevo)


def iniciar_sesion(username: str, password: str) -> dict:
    usuario = auth_repository.buscar_por_username(username.strip())
    if usuario is None or not usuario.is_active:
        raise ErrorAPI(401, "Credenciales inválidas")

    if not seguridad.verify_password(password, usuario.password_hash):
        raise ErrorAPI(401, "Credenciales inválidas")

    token, expires_in = seguridad.create_access_token(
        user_id=usuario.user_id,
        username=usuario.username,
        role=usuario.role,
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": expires_in,
        "user": _resumen_usuario(usuario),
    }


def cerrar_sesion(payload: dict) -> dict:
    auth_repository.revocar_token(
        jti=payload["jti"],
        revoked_at=_ahora(),
        expires_at=int(payload["exp"]),
    )
    return {"message": "Sesión cerrada correctamente"}


def crear_usuario_admin(username: str, password: str, role: str) -> dict:
    limpio = username.strip()
    if auth_repository.buscar_por_username(limpio) is not None:
        raise ErrorAPI(409, "Ya existe una cuenta administrativa con ese username")

    nuevo = AdminUser(
        user_id=str(uuid.uuid4()),
        username=limpio,
        password_hash=seguridad.hash_password(password),
        role=role,
        is_active=True,
        created_at=_ahora(),
    )
    try:
        auth_repository.crear_usuario(nuevo)
    except ErrorDuplicado as error:
        raise ErrorAPI(409, "Ya existe una cuenta administrativa con ese username") from error

    return _resumen_usuario(nuevo)


def listar_usuarios_admin() -> list[dict]:
    return [_resumen_usuario(u) for u in auth_repository.listar_usuarios()]
