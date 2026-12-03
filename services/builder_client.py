import httpx

import config
from errores import ErrorAPI


def _post_builder(path: str, payload: dict) -> dict:
    if not config.BUILDER_API_URL:
        raise ErrorAPI(
            503,
            "El servicio de publicación no está configurado en el servidor.",
        )

    if not config.BUILDER_API_KEY:
        raise ErrorAPI(
            503,
            "Falta la clave de servicio para conectar con el publicador.",
        )

    url = f"{config.BUILDER_API_URL}{path}"
    headers = {
        "X-API-Key": config.BUILDER_API_KEY,
        "Content-Type": "application/json",
    }

    try:
        response = httpx.post(
            url,
            json=payload,
            headers=headers,
            timeout=config.BUILDER_TIMEOUT_SECONDS,
        )
    except httpx.TimeoutException as exc:
        raise ErrorAPI(
            504,
            "El servicio de publicación tardó demasiado en responder.",
        ) from exc
    except httpx.RequestError as exc:
        raise ErrorAPI(
            503,
            "No se pudo conectar con el servicio de publicación.",
        ) from exc

    if response.status_code >= 400:
        detail = "No se pudo completar la operación en el publicador."

        try:
            body = response.json()
            if isinstance(body, dict) and "detail" in body:
                detail = str(body["detail"])
        except ValueError:
            pass

        raise ErrorAPI(
            response.status_code
            if response.status_code in (422, 424)
            else 502,
            detail,
        )

    return response.json()


def previsualizar_landing(sections: list[dict]) -> dict:
    return _post_builder(
        "/api/v1/build/landing/preview",
        {"sections": sections},
    )


def publicar_landing(sections: list[dict]) -> dict:
    return _post_builder(
        "/api/v1/build/landing/publish",
        {"sections": sections},
    )
