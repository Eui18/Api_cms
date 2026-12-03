import httpx

import config
from errores import ErrorAPI


def obtener_metricas_proyecto(project_id: str) -> dict:
    if project_id not in ("landing", "blog"):
        raise ErrorAPI(400, "El proyecto debe ser 'landing' o 'blog'.")
    if not config.METRICS_API_URL:
        raise ErrorAPI(503, "El servicio de analíticas no está configurado.")

    headers = {}
    if config.METRICS_ADMIN_API_KEY:
        headers["X-API-Key"] = config.METRICS_ADMIN_API_KEY

    try:
        res_summary = httpx.get(
            f"{config.METRICS_API_URL}/api/v1/projects/{project_id}/metrics",
            headers=headers,
            timeout=config.METRICS_TIMEOUT_SECONDS,
        )
        res_pages = httpx.get(
            f"{config.METRICS_API_URL}/api/v1/projects/{project_id}/pages",
            headers=headers,
            timeout=config.METRICS_TIMEOUT_SECONDS,
        )
        res_timeline = httpx.get(
            f"{config.METRICS_API_URL}/api/v1/projects/{project_id}/timeline",
            headers=headers,
            timeout=config.METRICS_TIMEOUT_SECONDS,
        )
    except httpx.TimeoutException as exc:
        raise ErrorAPI(504, "El servicio de analíticas tardó demasiado en responder.") from exc
    except httpx.RequestError as exc:
        raise ErrorAPI(503, "No se pudo conectar con el servicio de analíticas.") from exc

    if res_summary.status_code >= 400:
        raise ErrorAPI(502, "No se pudieron consultar las métricas del proyecto.")

    return {
        "summary": res_summary.json(),
        "pages": res_pages.json() if res_pages.status_code == 200 else [],
        "timeline": res_timeline.json() if res_timeline.status_code == 200 else [],
    }
