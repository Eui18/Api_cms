from errores import ErrorDuplicado

VIOLACION_UNICIDAD = "23505"

def relanzar_integridad(error):
    original = error.orig
    if getattr(original, "pgcode", None) == VIOLACION_UNICIDAD:
        raise ErrorDuplicado(original.diag.constraint_name) from error
    raise error