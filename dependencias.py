from fastapi import Header

import seguridad
from errores import ErrorAPI


def exigir_rol(authorization: str = Header(default="")):
    rol = seguridad.obtener_rol(authorization)
    if rol == "":
        raise ErrorAPI(401, "Falta un token válido")
    return rol


def exigir_autor(x_author_id: str = Header(default="")):
    autor = x_author_id.strip()
    if autor == "":
        raise ErrorAPI(422, "Falta la cabecera X-Author-Id")
    return autor


def exigir_clave_idempotencia(idempotency_key: str = Header(default="")):
    clave = idempotency_key.strip()
    if clave == "":
        raise ErrorAPI(422, "Falta la cabecera Idempotency-Key")
    return clave