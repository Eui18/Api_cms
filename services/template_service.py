import uuid
from datetime import datetime, timezone

from errores import ErrorAPI, ErrorDuplicado
from models.schemas import SectionTemplateCreateIn
from models.section_template import SectionTemplate
from repositories import template_repository


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _serializar(t: SectionTemplate) -> dict:
    return {
        "template_id": t.template_id,
        "name": t.name,
        "section_type": t.section_type,
        "description": t.description,
        "default_content": t.default_content or {},
        "preview_html": t.preview_html or "",
        "created_at": t.created_at,
    }


def sembrar_plantillas_iniciales() -> None:
    if template_repository.contar() > 0:
        return

    ahora = _ahora()
    presets = [
        SectionTemplate(
            template_id="tpl-sec-presentacion",
            name="Presentación / Hero",
            section_type="presentacion",
            description="Bloque principal de bienvenida con etiqueta, título, texto destacado y botones de acción.",
            default_content={
                "destacado": "Construyendo soluciones digitales claras y funcionales.",
                "descripcion": "Presentación personal con enfoque en proyectos y contacto directo.",
                "cta_principal": "Ver proyectos",
                "cta_secundario": "Contactarme",
                "image_url": "",
            },
            preview_html="<section style='padding:24px;font-family:Segoe UI,sans-serif'><span style='background:#FCF2FC;color:#BF26CD;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:700'>Presentación</span><h2 style='margin:10px 0 6px;color:#1F1D29'>Hola, soy Violeta.</h2><p style='color:#777780;margin:0'>Presentación principal con botones de acción.</p></section>",
            created_at=ahora,
        ),
        SectionTemplate(
            template_id="tpl-sec-servicios",
            name="Servicios / Objetivos (3 columnas)",
            section_type="servicios",
            description="Grilla de 3 tarjetas numeradas para mostrar servicios, objetivos o pilares de trabajo.",
            default_content={
                "items": [
                    {"titulo": "Desarrollo Web", "descripcion": "Interfaces limpias, rápidas y adaptadas a dispositivos móviles."},
                    {"titulo": "APIs y Backend", "descripcion": "Servicios REST organizados con bases de datos relacionales."},
                    {"titulo": "Documentación", "descripcion": "Guías claras para mantener y escalar cada proyecto."},
                ]
            },
            preview_html="<section style='padding:20px;font-family:Segoe UI,sans-serif;display:grid;grid-template-columns:repeat(3,1fr);gap:10px'><div style='border:1px solid #EBE3EE;border-radius:12px;padding:12px'><strong>1. Servicio</strong><p style='font-size:12px;color:#777780'>Descripción breve</p></div><div style='border:1px solid #EBE3EE;border-radius:12px;padding:12px'><strong>2. Servicio</strong><p style='font-size:12px;color:#777780'>Descripción breve</p></div><div style='border:1px solid #EBE3EE;border-radius:12px;padding:12px'><strong>3. Servicio</strong><p style='font-size:12px;color:#777780'>Descripción breve</p></div></section>",
            created_at=ahora,
        ),
        SectionTemplate(
            template_id="tpl-sec-proyectos",
            name="Proyectos (2 columnas)",
            section_type="proyectos",
            description="Tarjetas destacadas de proyectos con categoría, descripción y etiquetas tecnológicas.",
            default_content={
                "items": [
                    {"tipo": "Proyecto web", "titulo": "Nuevo Proyecto", "descripcion": "Descripción clara del problema resuelto y herramientas utilizadas.", "chips": ["Python", "FastAPI", "React"]}
                ]
            },
            preview_html="<section style='padding:20px;font-family:Segoe UI,sans-serif;display:grid;grid-template-columns:1fr 1fr;gap:12px'><div style='border:1px solid #EBE3EE;border-radius:12px;padding:14px'><span style='color:#BF26CD;font-size:11px;font-weight:700'>PROYECTO</span><h4 style='margin:4px 0'>Nombre del proyecto</h4><p style='font-size:12px;color:#777780;margin:0'>Resumen del alcance.</p></div><div style='border:1px solid #EBE3EE;border-radius:12px;padding:14px'><span style='color:#BF26CD;font-size:11px;font-weight:700'>APP</span><h4 style='margin:4px 0'>Segundo proyecto</h4><p style='font-size:12px;color:#777780;margin:0'>Resumen del alcance.</p></div></section>",
            created_at=ahora,
        ),
        SectionTemplate(
            template_id="tpl-sec-testimonios",
            name="Testimonios",
            section_type="testimonios",
            description="Bloque de reseñas o comentarios de colaboradores, docentes o clientes.",
            default_content={
                "items": [
                    {"titulo": "Colaboración destacada", "descripcion": "Excelente organización y claridad técnica en la entrega del proyecto."},
                    {"titulo": "Atención al detalle", "descripcion": "Código ordenado, bien documentado y fácil de mantener."},
                ]
            },
            preview_html="<section style='padding:20px;font-family:Segoe UI,sans-serif;background:#FCF2FC;border-radius:12px'><h4 style='margin:0 0 8px;color:#1F1D29'>Testimonios</h4><p style='font-size:13px;color:#777780;margin:0'>\"Excelente claridad técnica y entrega puntual.\"</p></section>",
            created_at=ahora,
        ),
        SectionTemplate(
            template_id="tpl-sec-tecnologias",
            name="Tecnologías (Chips)",
            section_type="tecnologias",
            description="Lista visual de etiquetas con herramientas, lenguajes y frameworks.",
            default_content={
                "chips": ["Python", "FastAPI", "TypeScript", "Next.js", "PostgreSQL"]
            },
            preview_html="<section style='padding:20px;font-family:Segoe UI,sans-serif'><div style='display:flex;gap:8px;flex-wrap:wrap'><span style='border:1px solid #EBE3EE;padding:5px 12px;border-radius:999px;font-size:12px'>Python</span><span style='border:1px solid #EBE3EE;padding:5px 12px;border-radius:999px;font-size:12px'>FastAPI</span><span style='border:1px solid #EBE3EE;padding:5px 12px;border-radius:999px;font-size:12px'>Next.js</span></div></section>",
            created_at=ahora,
        ),
        SectionTemplate(
            template_id="tpl-sec-contacto",
            name="Contacto (Tarjetas de enlace)",
            section_type="contacto",
            description="Tarjetas clicables para correo electrónico, GitHub y redes profesionales.",
            default_content={
                "cierre": "Abierta a nuevas colaboraciones y aprendizajes.",
                "items": [
                    {"tipo": "Correo", "titulo": "contacto@ejemplo.com", "href": "mailto:contacto@ejemplo.com"},
                    {"tipo": "GitHub", "titulo": "github.com/Eui18", "href": "https://github.com/Eui18"},
                ],
            },
            preview_html="<section style='padding:20px;font-family:Segoe UI,sans-serif;display:grid;grid-template-columns:1fr 1fr;gap:10px'><div style='border:1px solid #EBE3EE;border-radius:12px;padding:12px'><span style='font-size:11px;color:#BF26CD'>CORREO</span><div style='font-weight:700;font-size:13px'>contacto@ejemplo.com</div></div><div style='border:1px solid #EBE3EE;border-radius:12px;padding:12px'><span style='font-size:11px;color:#BF26CD'>GITHUB</span><div style='font-weight:700;font-size:13px'>github.com/Eui18</div></div></section>",
            created_at=ahora,
        ),
    ]
    for tpl in presets:
        template_repository.crear(tpl)


def listar_plantillas() -> list[dict]:
    return [_serializar(t) for t in template_repository.listar()]


def obtener_plantilla(template_id: str) -> dict:
    tpl = template_repository.buscar_por_id(template_id)
    if tpl is None:
        raise ErrorAPI(404, "La plantilla solicitada no existe.")
    return _serializar(tpl)


def crear_plantilla(datos: SectionTemplateCreateIn) -> dict:
    nueva = SectionTemplate(
        template_id=f"tpl-sec-{uuid.uuid4().hex[:8]}",
        name=datos.name.strip(),
        section_type=datos.section_type,
        description=datos.description.strip(),
        default_content=datos.default_content,
        preview_html=datos.preview_html,
        created_at=_ahora(),
    )
    try:
        return _serializar(template_repository.crear(nueva))
    except ErrorDuplicado as exc:
        raise ErrorAPI(409, "Ya existe una plantilla con ese nombre.") from exc
