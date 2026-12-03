
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from controllers import (
    auth_controller,
    blog_controller,
    landing_controller,
    metrics_proxy_controller,
    public_blog_controller,
    template_controller,
)
from database import Base, engine
from errores import ErrorAPI, describir_errores_validacion
from models.admin_user import AdminUser, RevokedToken  # noqa: F401
from models.blog_post import BlogPost  # noqa: F401
from models.landing_section import LandingSection  # noqa: F401
from models.section_template import SectionTemplate  # noqa: F401
from services import auth_service, landing_service, template_service

registro = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    Base.metadata.create_all(engine)
    auth_service.inicializar_admin_por_defecto()
    template_service.sembrar_plantillas_iniciales()
    landing_service.sembrar_secciones_iniciales()
    yield


app = FastAPI(
    title="cms-core-api",
    description=(
        "API Core del CMS: administración de landing page, "
        "blog, plantillas de sección y autenticación."
    ),
    lifespan=ciclo_de_vida,
)


@app.exception_handler(ErrorAPI)
async def manejar_error_api(request: Request, error: ErrorAPI):
    return JSONResponse(
        status_code=error.codigo,
        content={"error": error.mensaje},
    )


@app.exception_handler(RequestValidationError)
async def manejar_validacion(request: Request, error: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Por favor revisa los datos ingresados.",
            "details": describir_errores_validacion(error.errors()),
        },
    )


@app.exception_handler(OperationalError)
async def manejar_bd_no_disponible(request: Request, error: OperationalError):
    registro.error("No se pudo usar la base de datos", exc_info=error)
    return JSONResponse(
        status_code=503,
        content={
            "error": "La base de datos no está disponible en este momento."
        },
    )


@app.exception_handler(SQLAlchemyError)
async def manejar_error_bd(request: Request, error: SQLAlchemyError):
    registro.error("Error inesperado de base de datos", exc_info=error)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Ocurrió un problema interno al guardar la información."
        },
    )


@app.get("/health")
def health():
    return {"status": "ok", "service": "cms-core-api"}


app.include_router(auth_controller.router)
app.include_router(landing_controller.router)
app.include_router(blog_controller.router)
app.include_router(public_blog_controller.router)
app.include_router(template_controller.router)
app.include_router(metrics_proxy_controller.router)