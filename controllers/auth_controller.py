from fastapi import APIRouter, Depends

from dependencias import exigir_admin, exigir_sesion_actual
from models.schemas import AdminUserCreateIn, LoginIn
from services import auth_service

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login")
def login(datos: LoginIn):
    return auth_service.iniciar_sesion(datos.username, datos.password)


@router.post("/logout")
def logout(sesion: dict = Depends(exigir_sesion_actual)):
    return auth_service.cerrar_sesion(sesion["payload"])


@router.get("/me")
def me(sesion: dict = Depends(exigir_sesion_actual)):
    return sesion["user"]


@router.get("/users", dependencies=[Depends(exigir_admin)])
def listar_usuarios():
    return {"items": auth_service.listar_usuarios_admin()}


@router.post("/users", status_code=201, dependencies=[Depends(exigir_admin)])
def crear_usuario(datos: AdminUserCreateIn):
    return auth_service.crear_usuario_admin(datos.username, datos.password, datos.role)
