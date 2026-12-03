import uuid
from datetime import datetime, timezone

from errores import ErrorAPI
from models.landing_section import LandingSection
from models.schemas import LandingSectionCreateIn, LandingSectionUpdateIn
from repositories import landing_repository
from services import builder_client


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _serializar(s: LandingSection) -> dict:
    return {
        "section_id": s.section_id,
        "section_type": s.section_type,
        "title": s.title,
        "subtitle": s.subtitle or "",
        "content": s.content or {},
        "template_id": s.template_id,
        "order_index": s.order_index,
        "status": s.status,
        "build_status": s.build_status or "NONE",
        "build_error": s.build_error,
        "updated_at": s.updated_at,
        "published_at": s.published_at,
    }


def sembrar_secciones_iniciales() -> None:
    """Si la tabla está vacía, carga las secciones reales de landing-Vio/index.html."""
    if landing_repository.contar() > 0:
        return

    ahora = _ahora()
    iniciales = [
        LandingSection(
            section_id=str(uuid.uuid4()),
            section_type="presentacion",
            title="Hola, soy Violeta.",
            subtitle="Estudiante de Ingeniería en TI e Innovación Digital",
            content={
                "destacado": "Estoy aprendiendo a construir cosas que realmente pueda entender.",
                "descripcion": "Actualmente estoy fortaleciendo mis conocimientos de programación, desarrollo web y aplicaciones móviles mediante proyectos académicos y práctica constante.",
                "cta_principal": "Ver proyectos",
                "cta_secundario": "Contactarme",
                "image_url": "",
            },
            template_id="tpl-sec-presentacion",
            order_index=1,
            status="PUBLICADO",
            build_status="BUILT",
            created_at=ahora,
            updated_at=ahora,
            published_at=ahora,
        ),
        LandingSection(
            section_id=str(uuid.uuid4()),
            section_type="objetivos",
            title="Mis objetivos",
            subtitle="",
            content={
                "items": [
                    {"titulo": "Programar con bases firmes", "descripcion": "Mejorar mi programación y mis fundamentos para entender bien lo que escribo."},
                    {"titulo": "Web y móvil", "descripcion": "Seguir aprendiendo desarrollo web y desarrollo de aplicaciones móviles."},
                    {"titulo": "Inglés y chino", "descripcion": "Mejorar mi inglés y después aprender chino para acercarme a mis metas futuras."},
                ]
            },
            template_id="tpl-sec-servicios",
            order_index=2,
            status="PUBLICADO",
            build_status="BUILT",
            created_at=ahora,
            updated_at=ahora,
            published_at=ahora,
        ),
        LandingSection(
            section_id=str(uuid.uuid4()),
            section_type="como_trabajo",
            title="Cómo trabajo",
            subtitle="",
            content={
                "descripcion": "Cuando programo prefiero entender primero qué estoy haciendo. Después pruebo, me equivoco, corrijo y documento lo que hice con mis propias palabras para poder volver a entenderlo después.",
                "chips": ["Entender", "Probar", "Equivocarme", "Corregir", "Documentar"],
            },
            order_index=3,
            status="PUBLICADO",
            build_status="BUILT",
            created_at=ahora,
            updated_at=ahora,
            published_at=ahora,
        ),
        LandingSection(
            section_id=str(uuid.uuid4()),
            section_type="tecnologias",
            title="Tecnologías",
            subtitle="",
            content={
                "chips": ["Java", "Kotlin", "Jetpack Compose", "HTML", "CSS", "JavaScript", "SQL", "Git / GitHub", "Maven"],
            },
            template_id="tpl-sec-tecnologias",
            order_index=4,
            status="PUBLICADO",
            build_status="BUILT",
            created_at=ahora,
            updated_at=ahora,
            published_at=ahora,
        ),
        LandingSection(
            section_id=str(uuid.uuid4()),
            section_type="proyectos",
            title="Proyectos",
            subtitle="Proyectos académicos y de práctica con los que sigo aprendiendo.",
            content={
                "items": [
                    {"tipo": "Proyecto integrador", "titulo": "Funlish", "descripcion": "Proyecto relacionado con el aprendizaje de inglés, con desarrollo backend y frontend.", "chips": ["Java", "Javalin", "Maven", "MySQL", "React"]},
                    {"tipo": "App Android", "titulo": "Mi Presupuesto", "descripcion": "Aplicación móvil para organizar un presupuesto mensual, con ingresos, gastos y un porcentaje destinado al ahorro.", "chips": ["Kotlin", "Jetpack Compose", "ViewModel", "StateFlow"]},
                    {"tipo": "Proyecto académico", "titulo": "Proyecto de Estadística", "descripcion": "Proyecto de la materia de Estadística donde se aplican conceptos de estadística y análisis de datos.", "chips": []},
                    {"tipo": "Práctica", "titulo": "Aplicación de recetas", "descripcion": "Aplicación realizada como práctica para mostrar y organizar recetas.", "chips": []},
                ]
            },
            template_id="tpl-sec-proyectos",
            order_index=5,
            status="PUBLICADO",
            build_status="BUILT",
            created_at=ahora,
            updated_at=ahora,
            published_at=ahora,
        ),
        LandingSection(
            section_id=str(uuid.uuid4()),
            section_type="contacto",
            title="Contacto",
            subtitle="Puedes escribirme o encontrarme en estos lugares.",
            content={
                "cierre": "Estoy abierta a seguir aprendiendo y a conectar con otras personas interesadas en tecnología.",
                "items": [
                    {"tipo": "Correo institucional", "titulo": "253458@it2id.upchiapas.edu.mx", "href": "mailto:253458@it2id.upchiapas.edu.mx"},
                    {"tipo": "GitHub", "titulo": "github.com/Eui18", "href": "https://github.com/Eui18"},
                    {"tipo": "Instagram", "titulo": "@eui_yeo", "href": "https://www.instagram.com/eui_yeo/"},
                ],
            },
            template_id="tpl-sec-contacto",
            order_index=6,
            status="PUBLICADO",
            build_status="BUILT",
            created_at=ahora,
            updated_at=ahora,
            published_at=ahora,
        ),
    ]
    for sec in iniciales:
        landing_repository.crear(sec)


def listar_secciones(status: str = "") -> list[dict]:
    return [_serializar(s) for s in landing_repository.listar(status)]


def crear_seccion(datos: LandingSectionCreateIn) -> dict:
    ahora = _ahora()
    nueva = LandingSection(
        section_id=str(uuid.uuid4()),
        section_type=datos.section_type,
        title=datos.title.strip(),
        subtitle=datos.subtitle.strip(),
        content=datos.content,
        template_id=datos.template_id,
        order_index=datos.order_index,
        status="BORRADOR",
        build_status="NONE",
        created_at=ahora,
        updated_at=ahora,
    )
    return _serializar(landing_repository.crear(nueva))


def editar_seccion(section_id: str, cambios: LandingSectionUpdateIn) -> dict:
    seccion = landing_repository.buscar_por_id(section_id)
    if seccion is None:
        raise ErrorAPI(404, "La sección solicitada no existe.")

    enviados = cambios.model_fields_set
    if "title" in enviados and cambios.title is not None:
        seccion.title = cambios.title.strip()
    if "subtitle" in enviados and cambios.subtitle is not None:
        seccion.subtitle = cambios.subtitle.strip()
    if "content" in enviados and cambios.content is not None:
        seccion.content = cambios.content
    if "order_index" in enviados and cambios.order_index is not None:
        seccion.order_index = cambios.order_index

    # Guardar siempre como BORRADOR hasta que se publique explícitamente
    seccion.status = "BORRADOR"
    seccion.updated_at = _ahora()
    landing_repository.actualizar(seccion)
    return _serializar(seccion)


def eliminar_seccion(section_id: str) -> None:
    if not landing_repository.eliminar(section_id):
        raise ErrorAPI(404, "La sección solicitada no existe.")


def previsualizar_landing() -> dict:
    secciones = [_serializar(s) for s in landing_repository.listar()]
    if not secciones:
        raise ErrorAPI(422, "No hay secciones registradas para previsualizar.")
    return builder_client.previsualizar_landing(secciones)


def publicar_landing() -> dict:
    secciones = [_serializar(s) for s in landing_repository.listar()]
    if not secciones:
        raise ErrorAPI(422, "No hay secciones para publicar en la landing.")

    ahora = _ahora()
    try:
        resultado = builder_client.publicar_landing(secciones)
    except ErrorAPI as exc:
        landing_repository.marcar_todas_publicadas(ahora, "FAILED", exc.mensaje)
        raise

    landing_repository.marcar_todas_publicadas(ahora, "BUILT", None)
    return {
        "project": "landing",
        "status": "PUBLICADO",
        "published_at": ahora,
        "sections_count": len(secciones),
        **resultado,
    }
