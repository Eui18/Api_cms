import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from database import Base, engine
from errores import ErrorAPI, describir_errores_validacion
from models.plantilla import Plantilla  # noqa: F401 (registra la tabla en Base)
from models.documento import Documento  # noqa: F401 (registra la tabla en Base)
from services import plantilla_service
from controllers import plantilla_controller
from controllers import documento_controller

registro = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def ciclo_de_vida(app):
    Base.metadata.create_all(engine)
    plantilla_service.crear_plantillas_iniciales()
    yield


app = FastAPI(
    title="cms-core-api",
    description="API Core del CMS: gestión de documentos y plantillas.",
    lifespan=ciclo_de_vida
)


@app.exception_handler(ErrorAPI)
async def manejar_error_api(request: Request, error: ErrorAPI):
    return JSONResponse(status_code=error.codigo, content={"error": error.mensaje})


@app.exception_handler(RequestValidationError)
async def manejar_validacion(request: Request, error: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Datos inválidos",
            "details": describir_errores_validacion(error.errors())
        }
    )


@app.exception_handler(OperationalError)
async def manejar_bd_no_disponible(request: Request, error: OperationalError):
    registro.error("No se pudo usar la base de datos", exc_info=error)
    return JSONResponse(
        status_code=503,
        content={"error": "La base de datos no está disponible"}
    )


@app.exception_handler(SQLAlchemyError)
async def manejar_error_bd(request: Request, error: SQLAlchemyError):
    registro.error("Error inesperado de base de datos", exc_info=error)
    return JSONResponse(
        status_code=500,
        content={"error": "Error interno al acceder a la base de datos"}
    )

app.include_router(plantilla_controller.router)
app.include_router(documento_controller.router)