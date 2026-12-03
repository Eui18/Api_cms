from fastapi import Depends, Header

import seguridad
from errores import ErrorAPI
from repositories import auth_repository


def exigir_sesion_actual(authorization: str = Header(default="")) -> dict:
    payload = seguridad.decode_access_token(authorization)
    if payload is None:
        raise ErrorAPI(401, "Token inválido o expirado")

    if auth_repository.token_revocado(payload["jti"]):
        raise ErrorAPI(401, "La sesión fue cerrada; inicia sesión nuevamente")

    usuario = auth_repository.buscar_por_id(payload["sub"])
    if usuario is None or not usuario.is_active:
        raise ErrorAPI(401, "Usuario inactivo o inexistente")

    return {
        "payload": payload,
        "user": {
            "user_id": usuario.user_id,
            "username": usuario.username,
            "role": usuario.role,
        },
    }


def exigir_rol(sesion: dict = Depends(exigir_sesion_actual)) -> str:
    return sesion["user"]["role"]


def exigir_admin(rol: str = Depends(exigir_rol)) -> str:
    if rol != "admin":
        raise ErrorAPI(403, "Se requieren permisos de administrador")
    return rol


def exigir_autor(
    x_author_id: str = Header(default=""),
    sesion: dict = Depends(exigir_sesion_actual),
) -> str:
    autor = x_author_id.strip()
    if autor != "":
        return autor
    return sesion["user"]["username"]


def exigir_clave_idempotencia(idempotency_key: str = Header(default="")) -> str:
    clave = idempotency_key.strip()
    if clave == "":
        raise ErrorAPI(422, "Falta la cabecera Idempotency-Key")
    return clave