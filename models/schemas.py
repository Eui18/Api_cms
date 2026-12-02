import re
from typing import Annotated, Literal, get_args
from pydantic import AfterValidator, BaseModel, Field, model_validator

TipoContenido = Literal["BLOG", "LANDING"]

TIPOS_CONTENIDO = get_args(TipoContenido)
MAX_TITULO = 150
MAX_SLUG = 100
MAX_NOMBRE = 100
PATRON_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

def _limpiar_titulo(valor):
    valor = valor.strip()
    if not 1 <= len(valor) <= MAX_TITULO:
        raise ValueError("title debe tener de 1 a " + str(MAX_TITULO) + " caracteres")
    return valor


def _limpiar_slug(valor):
    valor = valor.strip().lower()
    if len(valor) > MAX_SLUG or PATRON_SLUG.fullmatch(valor) is None:
        raise ValueError(
            "slug inválido: usa letras minúsculas, números y guiones medios "
            "(sin espacios ni guiones al inicio o al final), máximo "
            + str(MAX_SLUG) + " caracteres"
        )
    return valor


def _limpiar_template_id(valor):
    valor = valor.strip()
    if valor == "":
        raise ValueError("template_id no puede estar vacío")
    return valor


def _limpiar_nombre(valor):
    valor = valor.strip()
    if not 1 <= len(valor) <= MAX_NOMBRE:
        raise ValueError("name debe tener de 1 a " + str(MAX_NOMBRE) + " caracteres")
    return valor


def _limpiar_secciones(valor):
    limpias = [seccion.strip() for seccion in valor]
    if "" in limpias:
        raise ValueError("sections no puede tener elementos vacíos")
    return limpias


Titulo = Annotated[str, AfterValidator(_limpiar_titulo)]
Slug = Annotated[str, AfterValidator(_limpiar_slug)]
IdPlantilla = Annotated[str, AfterValidator(_limpiar_template_id)]
NombrePlantilla = Annotated[str, AfterValidator(_limpiar_nombre)]
Secciones = Annotated[list[str], AfterValidator(_limpiar_secciones)]


class PlantillaIn(BaseModel):
    name: NombrePlantilla
    target_type: TipoContenido
    allow_published_edit: bool = False
    sections: Secciones = Field(default_factory=list)

    @model_validator(mode="after")
    def exigir_secciones(self):
        if len(self.sections) == 0:
            raise ValueError("La plantilla necesita al menos una sección")
        return self


class DocumentoIn(BaseModel):
    title: Titulo
    slug: Slug
    content_type: TipoContenido
    template_id: IdPlantilla
    content: str = ""
    summary: str = ""


class DocumentoUpdate(BaseModel):
    title: Titulo = ""
    content: str = ""
    summary: str = ""
    slug: Slug | None = None
    content_type: TipoContenido | None = None
    template_id: IdPlantilla | None = None