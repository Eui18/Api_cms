from errores import ErrorAPI

TAMANO_PAGINA = 20
MAX_PAGINA = 100000


def validar_pagina(page):
    if page < 1:
        raise ErrorAPI(400, "page debe ser 1 o mayor")
    if page > MAX_PAGINA:
        raise ErrorAPI(400, "page no puede ser mayor que " + str(MAX_PAGINA))


def calcular_desplazamiento(page):
    return (page - 1) * TAMANO_PAGINA


def armar_pagina(items, page, total):
    return {"items": items, "page": page, "total": total}