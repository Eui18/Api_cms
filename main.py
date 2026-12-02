from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from database import Base, engine
from errores import ErrorAPI, describir_errores_validacion
from models.plantilla import Plantilla
from models.documento import Documento  # noqa: F401 (registra la tabla en Base)
from repositories import plantilla_repository
from controllers import plantilla_controller
from controllers import documento_controller

Base.metadata.create_all(engine)

if len(plantilla_repository.listar("")) == 0:
    plantilla_repository.guardar(Plantilla(
        template_id="tpl-blog-01",
        name="Blog personal",
        target_type="BLOG",
        allow_published_edit=False,
        sections=["inicio", "entradas", "acerca"],
        created_at=datetime.now(timezone.utc).isoformat()
    ))
    plantilla_repository.guardar(Plantilla(
        template_id="tpl-landing-01",
        name="Landing profesional",
        target_type="LANDING",
        allow_published_edit=True,
        sections=["sobre-mi", "proyectos", "contacto"],
        created_at=datetime.now(timezone.utc).isoformat()
    ))

app = FastAPI(
    title="cms-core-api",
    description="API Core del CMS: gestión de documentos y plantillas."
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


app.include_router(plantilla_controller.router)
app.include_router(documento_controller.router)