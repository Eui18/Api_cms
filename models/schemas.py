import re
from typing import Any, Literal

from pydantic import AfterValidator, BaseModel, Field
from typing import Annotated

RolUsuario = Literal["admin", "editor"]
EstadoPublicacion = Literal["BORRADOR", "PUBLICADO"]
TipoSeccion = Literal[
    "presentacion",
    "objetivos",
    "como_trabajo",
    "tecnologias",
    "proyectos",
    "contacto",
    "servicios",
    "testimonios",
]

PATRON_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def _limpiar_texto(valor: str) -> str:
    return valor.strip()


def _limpiar_slug(valor: str) -> str:
    valor = valor.strip().lower()
    if len(valor) > 120 or PATRON_SLUG.fullmatch(valor) is None:
        raise ValueError(
            "El identificador (slug) solo acepta minúsculas, números y guiones medios."
        )
    return valor


Slug = Annotated[str, AfterValidator(_limpiar_slug)]
Texto = Annotated[str, AfterValidator(_limpiar_texto)]


# --- Auth ---

class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)


class AdminUserCreateIn(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=8, max_length=200)
    role: RolUsuario = "admin"


# --- Landing Sections ---

class LandingSectionCreateIn(BaseModel):
    section_type: TipoSeccion
    title: str = Field(min_length=1, max_length=150)
    subtitle: str = Field(default="", max_length=300)
    content: dict[str, Any] = Field(default_factory=dict)
    template_id: str | None = Field(default=None, max_length=64)
    order_index: int = Field(default=0, ge=0, le=100)


class LandingSectionUpdateIn(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    subtitle: str | None = Field(default=None, max_length=300)
    content: dict[str, Any] | None = None
    order_index: int | None = Field(default=None, ge=0, le=100)


# --- Blog Posts ---

class BlogPostCreateIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    slug: Slug
    category: str = Field(min_length=1, max_length=60)
    summary: str = Field(default="", max_length=400)
    content: str = Field(min_length=1)
    image_url: str | None = Field(default=None, max_length=500)
    meta_title: str | None = Field(default=None, max_length=160)
    meta_description: str | None = Field(default=None, max_length=300)


class BlogPostUpdateIn(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    category: str | None = Field(default=None, min_length=1, max_length=60)
    summary: str | None = Field(default=None, max_length=400)
    content: str | None = Field(default=None, min_length=1)
    image_url: str | None = Field(default=None, max_length=500)
    meta_title: str | None = Field(default=None, max_length=160)
    meta_description: str | None = Field(default=None, max_length=300)


# --- Section Templates ---

class SectionTemplateCreateIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    section_type: TipoSeccion
    description: str = Field(default="", max_length=300)
    default_content: dict[str, Any] = Field(default_factory=dict)
    preview_html: str = Field(default="")
