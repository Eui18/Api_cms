class ErrorAPI(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


class ErrorDuplicado(Exception):
    def __init__(self, restriccion):
        super().__init__("Valor duplicado en la restricción " + str(restriccion))
        self.restriccion = restriccion


MENSAJES_PYDANTIC = {
    "missing": "campo obligatorio",
    "string_type": "debe ser texto",
    "bool_type": "debe ser verdadero o falso",
    "bool_parsing": "debe ser verdadero o falso",
    "list_type": "debe ser una lista",
    "int_type": "debe ser un número entero",
    "int_parsing": "debe ser un número entero",
    "literal_error": "debe ser BLOG o LANDING",
    "json_invalid": "el cuerpo no es un JSON válido",
}


def describir_errores_validacion(errores):
    detalles = []
    for error in errores:
        campo = ".".join(str(parte) for parte in error.get("loc", ()))
        tipo = error.get("type", "")
        if tipo == "value_error":
            mensaje = error.get("msg", "").removeprefix("Value error, ")
        else:
            mensaje = MENSAJES_PYDANTIC.get(tipo, error.get("msg", "valor inválido"))
        detalles.append({"field": campo, "message": mensaje})
    return detalles